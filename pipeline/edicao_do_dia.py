#!/usr/bin/env python3
"""Edição simplificada via APIs públicas; sem dumps, banco, servidor ou dependências pip."""
import argparse,calendar,collections,datetime as dt,fcntl,json,os,re,subprocess,tempfile,time
from pathlib import Path
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
UA='AniversariosDeAlbums/4.0 (https://github.com/Moralezao)'
REASON='fonte única: MusicBrainz, sem segunda verificação'
MB='https://musicbrainz.org/ws/2/'
class APIError(RuntimeError):pass
class Client:
 def __init__(self):self.last=0;self.cache={};self.events=[]
 def get(self,url,missing_ok=False):
  if url in self.cache:return self.cache[url]
  for attempt in range(3):
   time.sleep(max(0,1.1-(time.monotonic()-self.last)))
   self.last=time.monotonic();start=self.last
   r=subprocess.run(['curl','--silent','--show-error','--location','--connect-timeout','10','--max-time','35','--user-agent',UA,'--header','Accept: application/json','--write-out','\n%{http_code}',url],capture_output=True,text=True)
   body,_,status=r.stdout.rpartition('\n')
   self.events.append({'url':url,'http':status,'tentativa':attempt+1,'erro':r.stderr or None,'duracao_ms':round((time.monotonic()-start)*1000),'em':dt.datetime.now(dt.timezone.utc).isoformat()})
   if status=='404' and missing_ok:self.cache[url]={};return {}
   if r.returncode==0 and status=='200':
    try:obj=json.loads(body)
    except ValueError:obj={'error':'JSON inválido'}
    if isinstance(obj,dict) and not obj.get('error'):self.cache[url]=obj;return obj
   if status not in ('429','500','502','503','504','000') and not r.returncode:break
   if attempt<2:time.sleep(2**(attempt+1))
  raise APIError(f'HTTP {status}, curl {r.returncode}: {body[:160] or r.stderr[:160]}')
 def mb(self,path,**params):return self.get(MB+path+'?'+urlencode(dict(params,fmt='json')))
 def pages(self,path,key,count_key,_mbid_prefix="",**params):
  offset=0;seen=set();rows=[]
  while True:
   obj=self.mb(path,limit=100,offset=offset,**params)
   if key not in obj or count_key not in obj:raise APIError('Resposta sem lista/contagem: '+path)
   # Search now caps retrieval at 500. Disjoint MBID-prefix queries keep
   # each page within the cap; verify the union against the parent count.
   if offset==0 and path.rstrip('/')=='release' and params.get('query') and int(obj[count_key])>500:
    if len(_mbid_prefix)>=36:raise APIError('Não foi possível particionar a busca')
    prefix=_mbid_prefix+('-' if len(_mbid_prefix) in (8,13,18,23) else '')
    merged={}
    for digit in '0123456789abcdef':
     part=prefix+digit
     sub=self.pages(path,key,count_key,_mbid_prefix=part,**dict(params,query='('+params['query']+') AND reid:'+part+'*'))
     if any(not row['id'].startswith(part) for row in sub):raise APIError('Partição de MBID não respeitada pela API')
     merged.update((row['id'],row) for row in sub)
    if len(merged)!=int(obj[count_key]):raise APIError('Contagem da busca mudou ou partição incompleta; repetir a consulta')
    return list(merged.values())
   batch=obj[key]
   if not batch and offset<int(obj[count_key]):raise APIError('Paginação incompleta: '+path)
   for row in batch:
    if row['id'] not in seen:seen.add(row['id']);rows.append(row)
   offset+=len(batch)
   if offset>=int(obj[count_key]):return rows
   if not batch:raise APIError('Paginação sem progresso')

def valid_date(s):
 try:return len(s or '')==10 and dt.date.fromisoformat(s) is not None
 except ValueError:return False

def eligible(rg):return rg.get('primary-type')=='Album' and set(rg.get('secondary-types') or []) <= {'Live'}
def event_dates(release,country):
 events=release.get('release-events') or []
 values=[e.get('date') or '' for e in events if country in (e.get('area') or {}).get('iso-3166-1-codes',[])]
 if not events and release.get('country')==country:values=[release.get('date') or '']
 return values

def earliest(releases,country,target):
 exact=[];uncertain=[]
 for r in releases:
  if r.get('status')!='Official':continue
  for d in event_dates(r,country):
   if valid_date(d):exact.append((d,r))
   else:
    # A partial/unknown national date could precede the target. Never fill it.
    lower=d+'-01-01' if len(d)==4 else d+'-01' if len(d)==7 else ''
    if not lower or lower<=target:uncertain.append(r['id'])
 if uncertain:return [],'edições nacionais com data ausente/parcial podem anteceder a data candidata'
 if not exact:return [],'sem lançamento nacional oficial com data completa'
 first=min(d for d,r in exact)
 if first!=target:return [],'primeiro lançamento nacional conhecido em '+first
 return sorted({r['id']:r for d,r in exact if d==first}.values(),key=lambda r:r['id']),None

def total_tracks(release):
 media=release.get('media') or []
 if not media:return None,None,None
 lengths=[];count=0
 for medium in media:
  tracks=list(medium.get('tracks') or [])
  if medium.get('pregap'):tracks=[medium['pregap']]+tracks
  if not tracks or len(medium.get('tracks') or [])!=medium.get('track-count'):return None,None,len(media)
  count+=len(tracks)
  for t in tracks:
   n=t.get('length')
   if not isinstance(n,int) or n<=0:return None,count if len(media)==1 else None,len(media)
   lengths.append(n)
 # Milliseconds are summed before conversion, no borrowed recording durations.
 return sum(lengths)/1000,count,len(media)

def area_country(client,area,visited=None):
 if not area:return None
 codes=area.get('iso-3166-1-codes') or []
 if len(codes)==1 and codes[0] not in ('XW','XE'):return codes[0]
 visited=set() if visited is None else visited
 ident=area.get('id')
 if not ident or ident in visited:return None
 visited.add(ident)
 obj=client.mb('area/'+ident,inc='area-rels');codes=obj.get('iso-3166-1-codes') or []
 if len(codes)==1:return codes[0]
 countries={area_country(client,r.get('area'),visited) for r in obj.get('relations',[]) if r.get('type')=='part of' and r.get('direction')=='backward'}-{None}
 return next(iter(countries)) if len(countries)==1 else None

def artist_country(client,credits):
 countries=[]
 for cr in credits:
  if not isinstance(cr,dict) or not cr.get('artist',{}).get('id'):continue
  a=client.mb('artist/'+cr['artist']['id'])
  country=a.get('country') or area_country(client,a.get('area'))
  if not country or country in ('XW','XE'):return None
  countries.append(country)
 return countries[0] if countries and len(set(countries))==1 else None

def search_query(date):
 # MB treats imprecise dates as ranges. Remove entries covering EVERY day
 # of the month, otherwise a day query includes tens of thousands of year-only
 # entries. Full dates are checked again in JSON. This is discovery, not a
 # completeness guarantee: a multi-event release spanning all days is omitted.
 d=dt.date.fromisoformat(date)
 all_days=' AND '.join(f'date:{d.year:04}-{d.month:02}-{i:02}' for i in range(1,calendar.monthrange(d.year,d.month)[1]+1))
 return f'date:{date} AND primarytype:album AND status:official AND NOT ({all_days})'

def make_card(client,rg,country,target,edition,credits=None):
 detail_error=None
 try:full=client.mb('release/'+edition['id'],inc='recordings+artist-credits+labels+release-groups')
 except APIError as e:
  # Eligibility was already checked. Keep the album with missing enrichment.
  full=edition;detail_error=str(e)
 seconds,ntracks,ndiscs=total_tracks(full)
 cover=None;cover_error=None
 try:
  art=client.get('https://coverartarchive.org/release/'+edition['id'],missing_ok=True)
  front=next((i for i in art.get('images',[]) if i.get('front') and i.get('approved')),None)
  if front:cover=(front.get('thumbnails') or {}).get('250') or front.get('image')
 except APIError as e:cover_error=str(e)
 labels=full.get('label-info') or []
 credit=full.get('artist-credit') or credits or []
 artist=''.join(x.get('name',x.get('artist',{}).get('name',''))+x.get('joinphrase','') for x in credit if isinstance(x,dict)) or None
 card=dict.fromkeys(['artista_original','titulo_original','titulo_traducao','data_anterior','grau','divergencia_duracao','produtor','posicao_discografia','conflitos','diferencas_streaming','estreia','ultima_obra_em_vida','premios_listas'])
 card.update(id_projeto='mbrg-'+rg['id'],mbid_release=edition['id'],artista=artist,titulo=full.get('title'),data=target,ano=int(target[:4]),pais_lancamento=country,pais_artista=country,marcacoes=['AO VIVO'] if 'Live' in (rg.get('secondary-types') or []) else [],generos=[],duracao_segundos=seconds,duracao_fonte='MusicBrainz: soma dos tempos das faixas da edição '+edition['id'] if seconds is not None else None,num_faixas=ntracks,num_discos=ndiscs,selo='; '.join(x.get('label',{}).get('name','') for x in labels if x.get('label')) or None,catalogo='; '.join(x['catalog-number'] for x in labels if x.get('catalog-number')) or None,codigo_barras=full.get('barcode') or None,formato=' + '.join(m.get('format','') for m in full.get('media',[]) if m.get('format')) or None,capa=cover,capa_edicao='edição nacional mais antiga documentada no MusicBrainz' if cover else None,notas=[],links=dict.fromkeys(['apple_music','qobuz','tidal','bandcamp','verificado_em']),contexto=[],faixas_essenciais=[],fontes_data=[{'nome':'MusicBrainz — edição nacional','classe':'S','url':'https://musicbrainz.org/release/'+edition['id']}],fonte_unica=True,criterio_pais='área/país do artista no MusicBrainz; sede histórica não verificada',erro_capa=cover_error,erro_detalhes=detail_error)
 return card

def statistics(edition):
 discs=edition['discos']
 return {'confirmados':0,'incluidos':len(discs),'por_grau':{'A':0,'B':0},'por_decada':{str(d):sum(d<=x['ano']<d+10 for x in discs) for d in range(1960,2020,10)},'por_pais':dict(collections.Counter(d['pais_lancamento'] for d in discs)),'por_tipo':dict(collections.Counter('ao_vivo' if d['marcacoes'] else 'estudio' for d in discs)),'candidatos_analisados':sum(c['candidatos'] or 0 for c in edition['cobertura']),'rejeitados_placeholder':None,'duracao_total_segundos':sum(d['duracao_segundos'] for d in discs if d['duracao_segundos'] is not None),'ate_35_min':sum(d['duracao_segundos'] is not None and d['duracao_segundos']<=2100 for d in discs),'acima_60_min':sum(d['duracao_segundos'] is not None and d['duracao_segundos']>3600 for d in discs)}

def generate(client,date,years=range(1960,2020)):
 years=tuple(years)
 edition={'meta':{'data':date.isoformat(),'data_extenso':None,'status':'SIMPLIFICADA','motivo_parcial':REASON,'versao_spec':'modo simples — decisão Gabriel 2026-12-01','gerada_em':dt.datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),'exemplo':False},'abertura':'Resultados da API MusicBrainz, sem segunda verificação. País conforme área do artista; dados históricos incompletos podem impedir inclusão.','cobertura':[],'discos':[],'historicos':[],'semanais':[],'nascidos_29_fev':[],'rankings':{},'destaques':[],'pendencias':[],'lacunas':[],'correcoes':[],'fontes_consultadas':['MusicBrainz API'],'fontes_inacessiveis':[]}
 groups={};scanned={};failures=[]
 for year in years:
  try:target=dt.date(year,date.month,date.day).isoformat()
  except ValueError:scanned[year]=[];continue
  try:
   hits=client.pages('release/','releases','count',query=search_query(target))
   selected=[r for r in hits if eligible(r.get('release-group',{})) and any(e.get('date')==target for e in (r.get('release-events') or [{'date':r.get('date')}]))]
   scanned[year]=sorted({r['release-group']['id'] for r in selected})
   for r in selected:
    entry=groups.setdefault((r['release-group']['id'],target),r)
    entry.setdefault('_countries_on_target',[])
    for e in r.get('release-events') or []:
     if e.get('date')==target:
      for code in (e.get('area') or {}).get('iso-3166-1-codes',[]):
       if code not in entry['_countries_on_target']:entry['_countries_on_target'].append(code)
    if not r.get('release-events') and r.get('date')==target and r.get('country'):entry['_countries_on_target'].append(r['country'])
  except APIError as e:
   scanned[year]=None;failures.append({'fonte':'MusicBrainz '+str(year),'erro':str(e)})
  print(json.dumps({'fase':'busca','ano':year,'candidatos':None if scanned[year] is None else len(scanned[year])}),flush=True)
 # Resolve artists in small batches rather than one network request per artist.
 artist_ids=sorted({a['artist']['id'] for r in groups.values() for a in r.get('artist-credit',[]) if isinstance(a,dict) and a.get('artist',{}).get('id')})
 for start in range(0,len(artist_ids),50):
  ids=artist_ids[start:start+50]
  try:
   result=client.pages('artist/','artists','count',query='arid:('+ ' OR '.join(ids)+')')
   for artist in result:
    if artist['id'] in ids:client.cache[MB+'artist/'+artist['id']+'?fmt=json']=artist
  except APIError:pass # Individual lookup remains the fallback; no fabricated country.
  print(json.dumps({'fase':'artistas','consultados':min(start+50,len(artist_ids)),'total':len(artist_ids)}),flush=True)
 for (gid,target),seed in groups.items():
  rg=seed['release-group'];artist=''.join(x.get('name','')+x.get('joinphrase','') for x in seed.get('artist-credit',[]))
  try:
   country=artist_country(client,seed.get('artist-credit',[]))
   if not country:raise APIError('país do artista ausente ou colaboração com países distintos')
   if country not in seed['_countries_on_target']:raise APIError('nenhum evento no país do artista nessa data na busca paginada')
   releases=client.pages('release','releases','release-count',**{'release-group':gid,'inc':'release-groups','status':'official'})
   originals,reason=earliest(releases,country,target)
   if not originals:raise APIError(reason)
   # Deterministic tie-break among original editions on the same date.
   card=make_card(client,rg,country,target,originals[0],seed.get('artist-credit'));card['edicoes_originais_mesma_data']=[r['id'] for r in originals]
   card['idade']=date.year-int(target[:4]);card['redondo']=card['idade'] in (10,20,25,30,40,50,60)
   edition['discos'].append(card)
  except APIError as e:edition['pendencias'].append({'artista':artist or None,'titulo':rg.get('title'),'ano':int(target[:4]),'motivo':str(e),'proxima_fonte':None,'mbid_release_group':gid})
  print(json.dumps({'fase':'ficha','titulo':rg.get('title'),'incluidos':len(edition['discos']),'pendentes':len(edition['pendencias'])},ensure_ascii=False),flush=True)
 discs=edition['discos'];discs.sort(key=lambda d:(d['data'],d['artista'] or '',d['id_projeto']))
 for year in years:
  n=sum(d['ano']==year for d in discs);pending=sum(d['ano']==year for d in edition['pendencias'])
  edition['cobertura'].append({'ano':year,'candidatos':None if scanned[year] is None else len(scanned[year]),'confirmados':0,'incluidos':n,'pendentes':pending,'precisao_dia':None if scanned[year] is None else len(scanned[year]),'consulta_concluida':scanned[year] is not None})
 edition['estatisticas']=statistics(edition)
 edition['fontes_inacessiveis']=failures
 if any('coverartarchive.org' in x['url'] for x in client.events):edition['fontes_consultadas'].append('Cover Art Archive — metadados de capas')
 edition['lacunas']=[{'escopo':'Cobertura da API','descricao':'Sem garantia de exaustividade. A busca elimina intervalos que cobrem todos os dias do mês (ano/mês incompletos); uma edição com eventos explícitos em todos esses dias também pode ficar fora. País é a área atual informada no MusicBrainz, sem verificação da sede histórica. Não há confirmação A/B.','fontes_tentadas':['MusicBrainz API'] }]
 edition['meta']['anos_consultados']=list(years)
 edition['meta']['execucao_concluida']=not failures
 edition['meta']['anos_com_falha']=[c['ano'] for c in edition['cobertura'] if not c['consulta_concluida']]
 return edition

def write_edition(root,data,events):
 out=root/'edicoes'/data['meta']['data'];out.mkdir(parents=True,exist_ok=True)
 raw=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
 template=(root/'template/edicao.html').read_text();marker='<script id="dados-edicao" type="application/json"></script>'
 if template.count(marker)!=1:raise ValueError('Marcador único de dados não encontrado no template')
 html=template.replace(marker,'<script id="dados-edicao" type="application/json">'+raw.replace('<','\\u003c')+'</script>')
 for name,text in [('edicao.json',raw),('index.html',html),('execucao.json',json.dumps({'requisicoes':events,'user_agent':UA},ensure_ascii=False,indent=2)+'\n')]:
  tmp=out/(name+'.tmp');tmp.write_text(text);tmp.replace(out/name)
 return out

def local_today(now=None):
 return (now or dt.datetime.now(dt.timezone.utc)).astimezone(ZoneInfo("America/Sao_Paulo")).date()

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data',type=dt.date.fromisoformat,default=None);a=p.parse_args();date=a.data or local_today()
 lock=ROOT/'.git/edicao-simples.lock'
 with lock.open('a') as f:
  try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('Outra edição está em execução; nenhuma requisição iniciada.')
  client=Client();edition=generate(client,date);out=write_edition(ROOT,edition,client.events)
  print(json.dumps({'diretorio':str(out),'estatisticas':edition['estatisticas'],'anos_com_falha':edition['meta']['anos_com_falha']},ensure_ascii=False))
  return 0 if edition['meta']['execucao_concluida'] else 2
if __name__=='__main__':raise SystemExit(main())
