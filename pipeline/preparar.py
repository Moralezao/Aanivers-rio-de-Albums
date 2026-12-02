"""Preparação local v3. Sem rede, importação, publicação ou auditor independente."""
import argparse,calendar,datetime as dt,hashlib,json,math,sqlite3,uuid
from pathlib import Path
from zoneinfo import ZoneInfo
VERSION='3.0.0'

def janela(d):
    return [(d+dt.timedelta(days=i)).isoformat() for i in range(7,31)]

def chaves_edicao(d):
    return ['02-28','02-29'] if (d.month,d.day)==(2,28) and not calendar.isleap(d.year) else [d.strftime('%m-%d')]

def amostra(ids,seed):
    if len(set(ids))!=len(ids):
        raise ValueError('IDs de versão duplicados')
    # Ordem determinística SHA256, com semente independente após congelar universo.
    ordered=sorted(ids,key=lambda i:(hashlib.sha256((seed+'\0'+i).encode()).hexdigest(),i))
    return ordered[:math.ceil(len(ids)/10)]

def decisao(erros,n,concluida=True):
    if n<0 or erros<0 or erros>n: raise ValueError('Contagens inválidas')
    if n==0:return 'sem_universo'
    if not concluida:return 'pendente'
    if erros*100<=2*n:return 'corrigir_e_liberar'
    if erros*100<=3*n:return 'revisar_e_ampliar'
    return 'revisao_integral'

def init_db(path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(path) as c:
        c.executescript('''
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS migrations(version TEXT PRIMARY KEY, applied_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS calendar_days(day_key TEXT PRIMARY KEY, state TEXT NOT NULL DEFAULT 'nao_investigado');
        CREATE TABLE IF NOT EXISTS runs(run_id TEXT PRIMARY KEY,mode TEXT NOT NULL, started_at TEXT NOT NULL,spec_version TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audit_batches(batch_id TEXT PRIMARY KEY,universe_hash TEXT NOT NULL,seed TEXT NOT NULL,algorithm TEXT NOT NULL,status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audit_samples(batch_id TEXT NOT NULL REFERENCES audit_batches(batch_id),record_version TEXT NOT NULL,PRIMARY KEY(batch_id,record_version));
        ''')
        d=dt.date(2000,1,1)
        c.executemany('INSERT OR IGNORE INTO calendar_days(day_key) VALUES(?)', [((d+dt.timedelta(days=i)).strftime('%m-%d'),) for i in range(366)])
        c.execute('INSERT OR IGNORE INTO migrations VALUES (?,?)',(VERSION,dt.datetime.now(dt.timezone.utc).isoformat()))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',required=True,help='Data local YYYY-MM-DD')
    p.add_argument('--destino',type=Path,required=True)
    args=p.parse_args(); d=dt.date.fromisoformat(args.data); out=args.destino;out.mkdir(parents=True,exist_ok=True)
    init_db(out/'preparacao.sqlite3')
    payload={'schema_version':VERSION,'data_local':d.isoformat(),'timezone':'America/Sao_Paulo','janela':janela(d),'chaves_edicao':chaves_edicao(d),'catalogo_importado':False,'auditoria_independente_executada':False,'estado':'preparacao'}
    artifact=out/f'plano-{d.isoformat()}.json';artifact.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    now=dt.datetime.now(dt.timezone.utc)
    event={'schema_version':VERSION,'run_id':str(uuid.uuid4()),'timestamp':now.isoformat(),'data_local':now.astimezone(ZoneInfo('America/Sao_Paulo')).date().isoformat(),'timezone':'America/Sao_Paulo','fase':'preparacao','modo':'preparacao','resultado':'ok','consultas_externas':0,'artefato':artifact.name,'sha256':hashlib.sha256(artifact.read_bytes()).hexdigest()}
    with (out/'execucoes.jsonl').open('a') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
    print(json.dumps(payload,ensure_ascii=False))
if __name__=='__main__':main()
