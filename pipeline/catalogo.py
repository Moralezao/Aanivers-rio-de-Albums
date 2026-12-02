"""Ingestão de descoberta v3.1: nunca promove registros importados a A/B."""
import argparse,csv,datetime as dt,gzip,hashlib,json,sqlite3,tarfile,time,uuid,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def digest(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def db(path):
 c=sqlite3.connect(path);c.execute('PRAGMA foreign_keys=ON');c.execute('PRAGMA journal_mode=WAL')
 c.executescript('''
 CREATE TABLE IF NOT EXISTS migrations(version TEXT PRIMARY KEY);
 INSERT OR IGNORE INTO migrations VALUES('3.1.0');
 CREATE TABLE IF NOT EXISTS imports(id TEXT PRIMARY KEY,source TEXT NOT NULL,sha256 TEXT NOT NULL,url TEXT NOT NULL,status TEXT NOT NULL,seen INTEGER DEFAULT 0,retained INTEGER DEFAULT 0, UNIQUE(source,sha256));
 CREATE TABLE IF NOT EXISTS discoveries(source TEXT NOT NULL,external_id TEXT NOT NULL,import_id TEXT NOT NULL REFERENCES imports(id),artist TEXT,title TEXT,date_claim TEXT,precision TEXT,primary_type TEXT,secondary_types TEXT,raw_json TEXT NOT NULL, PRIMARY KEY(source,external_id,import_id));
 CREATE TABLE IF NOT EXISTS calendar(day_key TEXT PRIMARY KEY,state TEXT NOT NULL DEFAULT 'nao_investigado');
 CREATE TABLE IF NOT EXISTS candidates(id TEXT PRIMARY KEY,data_json TEXT NOT NULL,grade TEXT NOT NULL DEFAULT 'C' CHECK(grade IN ('A','B','C','D')),version INTEGER NOT NULL DEFAULT 1);
 CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY,url TEXT NOT NULL,class TEXT CHECK(class IN ('P','S','T')),genealogy TEXT,accessed_at TEXT,locator TEXT);
 CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY,candidate_id TEXT REFERENCES candidates(id),source_id TEXT REFERENCES sources(id),field TEXT,value TEXT,reviewed_by TEXT);
 CREATE TABLE IF NOT EXISTS statements(id TEXT PRIMARY KEY,candidate_id TEXT REFERENCES candidates(id),text TEXT NOT NULL,text_hash TEXT NOT NULL,version INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS statement_evidence(statement_id TEXT REFERENCES statements(id),evidence_id TEXT REFERENCES evidence(id),PRIMARY KEY(statement_id,evidence_id));
 CREATE TABLE IF NOT EXISTS durations(candidate_id TEXT REFERENCES candidates(id),edition_id TEXT,seconds INTEGER,source_id TEXT REFERENCES sources(id),PRIMARY KEY(candidate_id,edition_id,source_id));
 CREATE TABLE IF NOT EXISTS links(candidate_id TEXT REFERENCES candidates(id),platform TEXT,url TEXT,verified_at TEXT,country TEXT,PRIMARY KEY(candidate_id,platform));
 CREATE TABLE IF NOT EXISTS covers(id TEXT PRIMARY KEY,candidate_id TEXT REFERENCES candidates(id),origin_url TEXT,sha256 TEXT,rights_json TEXT,cache_path TEXT);
 CREATE TABLE IF NOT EXISTS ratings(candidate_id TEXT REFERENCES candidates(id),platform TEXT,value REAL,scale REAL,votes INTEGER,accessed_at TEXT,PRIMARY KEY(candidate_id,platform,accessed_at));
 CREATE TABLE IF NOT EXISTS corrections(id TEXT PRIMARY KEY,candidate_id TEXT REFERENCES candidates(id),old_json TEXT,new_json TEXT,reason TEXT,source_id TEXT REFERENCES sources(id),created_at TEXT);
 CREATE TABLE IF NOT EXISTS submissions(id TEXT PRIMARY KEY,candidate_id TEXT REFERENCES candidates(id),proposal_json TEXT,approved_hash TEXT,reviewer TEXT,remote_id TEXT,status TEXT DEFAULT 'rascunho');
 CREATE TABLE IF NOT EXISTS audits(id TEXT PRIMARY KEY,universe_hash TEXT,seed TEXT,status TEXT DEFAULT 'nao_executada',independent_session TEXT);
 CREATE TABLE IF NOT EXISTS editions(id TEXT PRIMARY KEY,date TEXT,snapshot_hash TEXT,status TEXT DEFAULT 'PARCIAL',rights_review TEXT);
 CREATE TABLE IF NOT EXISTS deliveries(edition_id TEXT REFERENCES editions(id),channel TEXT,status TEXT,PRIMARY KEY(edition_id,channel));
 ''')
 fields=json.loads((Path(__file__).parent/'campos_v2.json').read_text())
 present={r[1] for r in c.execute('PRAGMA table_info(candidates)')}
 for field in fields:
  if field not in present:c.execute('ALTER TABLE candidates ADD COLUMN '+field+' TEXT')
 start=dt.date(2000,1,1)
 c.executemany('INSERT OR IGNORE INTO calendar(day_key) VALUES(?)',[((start+dt.timedelta(days=i)).strftime('%m-%d'),) for i in range(366)])
 c.commit();return c

def precision(s):
 try:
  if len(s)==10:dt.date.fromisoformat(s);return 'dia'
  if len(s)==7:dt.date.fromisoformat(s+'-01');return 'mes'
  if len(s)==4 and 1<=int(s)<=9999:return 'ano'
 except ValueError:pass
 return 'desconhecida'

def mb_records(path):
 with tarfile.open(path,'r|xz') as tar:
  for member in tar:
   if member.name=='mbdump/release-group':
    for line in tar.extractfile(member):
     o=json.loads(line);date=o.get('first-release-date','')
     # Preserve discovery semantics: worldwide first date is NOT national date.
     core={k:o.get(k) for k in ('id','title','first-release-date','primary-type','secondary-types','artist-credit','releases','relations')}
     artist=''.join(x.get('name',x.get('artist',{}).get('name',''))+x.get('joinphrase','') for x in o.get('artist-credit',[]) if isinstance(x,dict))
     yield (o['id'],artist,o.get('title'),date,o.get('primary-type'),o.get('secondary-types',[]),core)

def discogs_records(path):
 with gzip.open(path,'rb') as f:
  context=ET.iterparse(f,events=('start','end'));_,root=next(context)
  for event,e in context:
   if event=='end' and e.tag=='master':
    core={'id':e.get('id'),'title':e.findtext('title'),'year':e.findtext('year'),'main_release':e.findtext('main_release'),'artists':[{'id':a.findtext('id'),'name':a.findtext('name'),'join':a.findtext('join')} for a in e.findall('artists/artist')]}
    artist=' / '.join(a['name'] or '' for a in core['artists'])
    yield (core['id'],artist,core['title'],core['year'] or '',None,[],core)
    root.clear()

def discogs_release_records(path):
 with gzip.open(path,'rb') as f:
  context=ET.iterparse(f,events=('start','end'));_,root=next(context)
  for event,e in context:
   if event=='end' and e.tag=='release':
    core={'id':e.get('id'),'title':e.findtext('title'),'date':e.findtext('released'),'country':e.findtext('country'),'master_id':e.findtext('master_id'),'artists':[{'id':a.findtext('id'),'name':a.findtext('name')} for a in e.findall('artists/artist')],'formats':[{'name':a.get('name'),'descriptions':[d.text for d in a.findall('descriptions/description')]} for a in e.findall('formats/format')],'labels':[dict(a.attrib) for a in e.findall('labels/label')],'tracks':[{'position':a.findtext('position'),'title':a.findtext('title'),'duration':a.findtext('duration')} for a in e.findall('tracklist/track')]}
    desc=[v for a in core['formats'] for v in a['descriptions']]
    yield(core['id'],' / '.join(a['name'] or '' for a in core['artists']),core['title'],core['date'] or '', 'Album' if 'Album' in desc else None,desc,core)
    root.clear()


def ingest(c,path,source,url,expected,log,mode="real"):
 actual=digest(path)
 if actual!=expected:raise ValueError('SHA256 diferente do manifesto: importação bloqueada')
 iid=source+':'+actual
 old=c.execute('SELECT status FROM imports WHERE id=?',(iid,)).fetchone()
 if old and old[0]=='complete':return {'status':'already_imported','import_id':iid}
 c.execute('INSERT OR IGNORE INTO imports(id,source,sha256,url,status) VALUES(?,?,?,?,?)',(iid,source,actual,url,'running'));c.commit()
 seen=retained=0;t=time.monotonic();run=str(uuid.uuid4())
 def event(status):
  obj={'run_id':run,'schema_version':'3.1.0','spec_version':'v3','phase':'importacao','source':source,'url':url,'status':status,'seen':seen,'retained':retained,'duration_ms':round((time.monotonic()-t)*1000),'timestamp':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':mode,'import_id':iid}
  with log.open('a') as f:f.write(json.dumps(obj,ensure_ascii=False)+'\n')
  print(json.dumps(obj),flush=True)
 event('start')
 try:
  for ident,artist,title,date,typ,secondary,core in ({'musicbrainz':mb_records,'discogs':discogs_records,'discogs-releases':discogs_release_records}[source](path)):
   seen+=1
   # Out-of-range and unknown years are retained for later national-date checks;
   # no national eligibility is inferred from a world date or a master year.
   c.execute('INSERT OR IGNORE INTO discoveries VALUES(?,?,?,?,?,?,?,?,?,?)',(source,ident,iid,artist,title,date,precision(date),typ,json.dumps(secondary),json.dumps(core,ensure_ascii=False)))
   retained+=1
   if seen%10000==0:
    c.execute('UPDATE imports SET seen=?,retained=? WHERE id=?',(seen,retained,iid));c.commit()
    if seen%100000==0:event('progress')
  if seen==0:raise ValueError('Nenhum registro reconhecido: arquivo vazio ou esquema incompatível')
  c.execute("UPDATE imports SET status='complete',seen=?,retained=? WHERE id=?",(seen,retained,iid));c.commit();event('complete')
 except BaseException:
  c.rollback();c.execute("UPDATE imports SET status='interrupted' WHERE id=?",(iid,));c.commit();event('interrupted');raise
 return {'status':'complete','seen':seen,'retained':retained}

def export(c,out):
 out.mkdir(exist_ok=True,parents=True)
 # Discovery totals are not eligible albums or a documentary ceiling.
 rows=c.execute('''SELECT d.source,substr(date_claim,1,4) AS year,precision,count(*) FROM discoveries d JOIN imports i ON i.id=d.import_id WHERE i.status='complete' AND i.rowid=(SELECT max(j.rowid) FROM imports j WHERE j.source=i.source AND j.status='complete') AND substr(date_claim,1,4) BETWEEN '1960' AND '2019' GROUP BY d.source,year,precision ORDER BY d.source,year,precision''').fetchall()
 with (out/'cobertura-descoberta.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['fonte','ano_declarado','precisao','registros_brutos_nao_validados']);w.writerows(rows)
 with (out/'datas-declaradas.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['fonte','ano','mes_dia_declarado','registros_brutos','natureza'])
  for source,year,day,n in c.execute("SELECT d.source,substr(date_claim,1,4),substr(date_claim,6,5),count(*) FROM discoveries d JOIN imports i ON i.id=d.import_id WHERE i.status='complete' AND i.rowid=(SELECT max(j.rowid) FROM imports j WHERE j.source=i.source AND j.status='complete') AND precision='dia' AND substr(date_claim,1,4) BETWEEN '1960' AND '2019' GROUP BY d.source,substr(date_claim,1,4),substr(date_claim,6,5)"):
   w.writerow([source,year,day,n,'Data de fonte; país original e elegibilidade não validados'])
 summary={'imports':[dict(zip(['source','status','seen','retained'],r)) for r in c.execute('SELECT source,status,seen,retained FROM imports')],'confirmed':c.execute("SELECT count(*) FROM candidates WHERE grade IN ('A','B')").fetchone()[0],'teto_documental':None,'national_dates_validated':False,'status':'PARCIAL'}
 (out/'execucao.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');return summary

def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['init','import','export']);p.add_argument('--db',type=Path,default=ROOT/'dados/catalogo.sqlite3');p.add_argument('--source',choices=['musicbrainz','discogs','discogs-releases']);p.add_argument('--file',type=Path);p.add_argument('--url');p.add_argument('--sha256');a=p.parse_args();a.db.parent.mkdir(parents=True,exist_ok=True);c=db(a.db)
 if a.action=='import':
  if not all([a.source,a.file,a.url,a.sha256]):p.error('import exige source,file,url,sha256')
  print(ingest(c,a.file,a.source,a.url,a.sha256,ROOT/'dados/execucoes.jsonl'))
 if a.action=='export':print(export(c,ROOT/'auditoria/logs/fase0-evidencias'))
 c.close()
if __name__=='__main__':main()
