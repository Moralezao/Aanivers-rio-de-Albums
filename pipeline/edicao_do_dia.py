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
TENTATIVAS=5
class APIError(RuntimeError):pass
class Client:
 def __init__(self):self.last=0;self.cache={};self.events=[]
 def get(self,url,missing_ok=False):
  if url in self.cache:return self.cache[url]
  for attempt in range(TENTATIVAS):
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
   if attempt<TENTATIVAS-1:time.sleep(min(60,2**(attempt+1)))
  raise APIError(f'HTTP {status}, curl {r.returncode}: {body[:160] or r.stderr[:160]}')
 def mb(self,path,**params):return self.get(MB+path+'?'+urlencode(dict(params,fmt='json')))
 def pages(self,path,key,count_key,_mbid_prefix="",**params):
  offset=0;seen=set();rows=[]
  while True:
   obj=self.mb(path,limit=100,offset=offset,**params)
   if key not in obj or count_key not in obj:raise APIError('Resposta sem lista/contagem: '+path)
   # Search now caps retrieval at 500. Disjoint MBID-prefix queries keep
   # each page within the cap; verify the union against the parent count.
   campo={'release':'reid','release-group':'rgid'}.get(path.rstrip('/'))
   if offset==0 and campo and params.get('query') and int(obj[count_key])>500:
    if len(_mbid_prefix)>=36:raise APIError('Não foi possível particionar a busca')
    prefix=_mbid_prefix+('-' if len(_mbid_prefix) in (8,13,18,23) else '')
    merged={}
    for digit in '0123456789abcdef':
     part=prefix+digit
     sub=self.pages(path,key,count_key,_mbid_prefix=part,**dict(params,query='('+params['query']+') AND '+campo+':'+part+'*'))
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

# ---------------------------------------------------------------------------
# Modo simples v2 (decisão do Gabriel, 03/12/2026)
# - Base da lista principal: gêneros da lista do Gabriel (pipeline/generos_base.json)
#   e seus subgêneros; ou disco historicamente relevante (página na Wikipedia/Wikidata).
# - Discos antes descartados por incerteza de data/país voltam, com etiqueta.
# - O restante vai para "outros", resumido: nada some sem registro.
# ---------------------------------------------------------------------------
# Raiz no fim da palavra -> gênero da base que a representa (krautrock, deathcore, synthwave...)
RAIZES={'rock':'rock','pop':'pop','metal':'metal','punk':'punk rock','folk':'folk','jazz':'jazz','core':'hardcore','wave':'new wave','hop':'hip hop','house':'house','techno':'techno','blues':'blues','soul':'soul','funk':'funk','country':'country','ambient':'ambient','noise':'noise','drone':'drone','emo':'emo','trap':'trap','gaze':'shoegaze'}
APELIDOS={'rap':'hip hop','hiphop':'hip hop','electronica':'electronic','electro':'electronic','edm':'electronic dance','rock and roll':'rock','rockabilly':'rock','rhythm and blues':'r and b','doo wop':'soul','latin':'hispanic','baroque':'classical','opera':'classical','romantic':'classical','chamber music':'classical','contemporary classical':'modern classical','minimalism':'modern classical','avant garde':'experimental','avantgarde':'experimental','singer songwriter':'singer songwriter','mpb':'mpb','musica popular brasileira':'mpb','música popular brasileira':'mpb','britpop':'britpop','dubstep':'electronic','drum and bass':'electronic','breakbeat':'electronic','jungle':'electronic','trance':'electronic','uk garage':'electronic','grime':'hip hop','visual kei':'rock','new age':'ambient'}
IGNORAR={'scene','scenes and movements'}
# Decisão do Gabriel (03/12/2026): anime, idol e K-pop saem da lista principal (vão para "Outros"),
# a menos que o disco também seja de rock, metal, jazz, noise ou cena underground.
EXCLUIR=('anime','anison','anisong','idol','k pop','kpop','korean pop','seiyuu','seiyu','vtuber','virtual youtuber','hololive','nijisanji')
FICAM=('rock','metal','jazz','noise','punk','core','experimental','industrial','drone','ambient','psych','prog','gaze','grunge','sludge','doom','krautrock','post')

def motivo_exclusao_genero(generos,na_base):
 """Devolve a etiqueta que tira o disco da lista principal, ou None."""
 marcados=[g for g in generos if any(re.search(r'(^| )'+re.escape(x)+r'( |$)',norm_genero(g)) for x in EXCLUIR)]
 if not marcados:return None
 if any(any(f in norm_genero(b) for f in FICAM) for b in na_base):return None
 return marcados[0]

def norm_genero(s):
 s=(s or '').lower().replace('&',' and ').replace('[',' ').replace(']',' ')
 s=re.sub(r'[-_/⁄,.]+',' ',s)
 s=re.sub(r'\s+',' ',s).strip()
 if s.endswith(' music') and s!='music':s=s[:-6]
 return s

def carregar_base(path=None):
 path=path or ROOT/'pipeline/generos_base.json'
 itens=json.loads(Path(path).read_text())['generos']
 base={}
 for item in itens:
  for parte in re.split(r'\s*[/⁄]\s*',item):
   n=norm_genero(parte)
   if n and n not in IGNORAR:base.setdefault(n,item)
 return base

def generos_na_base(generos,base):
 """Devolve os gêneros da base que cobrem cada gênero informado (igualdade, sufixo ou raiz)."""
 achados=[]
 for g in generos:
  n=norm_genero(g)
  if not n:continue
  n=APELIDOS.get(n,n)
  ultima=n.split()[-1]
  # O mais específico vence: igualdade, depois o sufixo mais longo, depois a raiz.
  if n in base:escolha=base[n]
  else:
   sufixos=[b for b in base if n.endswith(' '+b)]
   raizes=[r for r in RAIZES if ultima.endswith(r) and RAIZES[r] in base]
   escolha=base[max(sufixos,key=len)] if sufixos else base[RAIZES[max(raizes,key=len)]] if raizes else None
  if escolha and escolha not in achados:achados.append(escolha)
 return achados

def classificar_data(releases,country,target):
 """Decide se `target` é o aniversário do álbum.
 Retorna (edicoes_originais, marcacoes, motivo_exclusao, historico)."""
 exatas_nac=[];incertas_nac=False;exatas_mundo=[];incertas_mundo=False
 for r in releases:
  if r.get('status')!='Official':continue
  eventos=r.get('release-events') or ([{'date':r.get('date'),'area':{'iso-3166-1-codes':[r.get('country')]}}] if r.get('date') or r.get('country') else [])
  for e in eventos:
   d=e.get('date') or '';codes=(e.get('area') or {}).get('iso-3166-1-codes') or []
   nac=country is not None and country in codes
   if valid_date(d):
    exatas_mundo.append((d,r))
    if nac:exatas_nac.append((d,r))
   else:
    lower=d+'-01-01' if len(d)==4 else d+'-01' if len(d)==7 else ''
    if not lower or lower<=target:
     incertas_mundo=True
     if nac:incertas_nac=True
 def edicoes(lista,data):return sorted({r['id']:r for d,r in lista if d==data}.values(),key=lambda r:r['id'])
 primeira_mundo=min((d for d,r in exatas_mundo),default=None)
 if exatas_nac:
  primeira_nac=min(d for d,r in exatas_nac)
  if primeira_nac==target:
   return edicoes(exatas_nac,target),(['DATA INCERTA'] if incertas_nac else []),None,False
  # Data nacional é outra. Se hoje for o primeiro lançamento mundial, o disco entra com DATA MUNDIAL
  # (ex.: December's Children, lançado só nos EUA em 1965); o motivo vira nota de conflito.
  if primeira_mundo==target and primeira_nac>target:
   marcas=['DATA MUNDIAL']+(['DATA INCERTA'] if incertas_mundo else [])
   return edicoes(exatas_mundo,target),marcas,'lançamento no país do artista só em '+primeira_nac,False
  return [],[],'primeiro lançamento nacional conhecido em '+primeira_nac,False
 # Sem data nacional completa (ou país desconhecido): usa o primeiro lançamento mundial.
 if primeira_mundo==target:
  marcas=['PAÍS INCERTO' if country is None else 'DATA MUNDIAL']
  if incertas_mundo or incertas_nac:marcas.append('DATA INCERTA')
  return edicoes(exatas_mundo,target),marcas,None,False
 if primeira_mundo:return [],[],'primeiro lançamento conhecido em '+primeira_mundo,False
 return [],[],'sem lançamento oficial com data completa',False

WD='https://query.wikidata.org/sparql'
TIPOS_WD='wd:Q482994 wd:Q208569 wd:Q209939 wd:Q222910'

def consulta_wikidata(date,years):
 """SPARQL: álbuns com data de publicação exata (precisão de dia) neste dia, nos anos pedidos, com ID do MusicBrainz."""
 datas=[]
 for y in years:
  try:datas.append('"'+dt.date(y,date.month,date.day).isoformat()+'T00:00:00Z"^^xsd:dateTime')
  except ValueError:pass
 return ('SELECT DISTINCT ?item ?date ?rg WHERE { VALUES ?date { '+' '.join(datas)+' } '
  '?item p:P577 ?st . ?st psv:P577 ?tv . ?tv wikibase:timeValue ?date ; wikibase:timePrecision 11 . '
  '?item wdt:P31 ?tipo ; wdt:P436 ?rg . VALUES ?tipo { '+TIPOS_WD+' } }')

def buscar_wikidata(client,date,years):
 """Devolve {(release_group, data): QID} dos álbuns que o Wikidata data neste dia."""
 if not years or not hasattr(client,'get'):return {}
 obj=client.get(WD+'?'+urlencode({'format':'json','query':consulta_wikidata(date,years)}))
 achados={}
 for b in ((obj or {}).get('results') or {}).get('bindings') or []:
  rg=(b.get('rg') or {}).get('value');d=((b.get('date') or {}).get('value') or '')[:10];q=((b.get('item') or {}).get('value') or '').rsplit('/',1)[-1]
  if rg and valid_date(d) and int(d[:4]) in years:achados.setdefault((rg,d),q)
 return achados

def edicao_mais_antiga(releases):
 """Edição oficial mais antiga (por data, mesmo incompleta); serve de base para a ficha quando a data vem do Wikidata."""
 oficiais=[r for r in releases if r.get('status')=='Official'] or list(releases)
 def chave(r):
  ds=[e.get('date') for e in (r.get('release-events') or [{'date':r.get('date')}]) if e.get('date')]
  return (min(ds) if ds else '9999',r['id'])
 return min(oficiais,key=chave) if oficiais else None

def detalhes_grupo(client,gid,artist_cache_tags):
 """Gêneros (grupo > artista), relevância histórica (Wikipedia/Wikidata) e nota no MusicBrainz."""
 try:rg=client.mb('release-group/'+gid,inc='genres+tags+url-rels+ratings')
 except APIError as e:return [],'erro: '+str(e)[:80],False,None,None
 gen=[g['name'] for g in rg.get('genres') or [] if g.get('name')]
 fonte='MusicBrainz: gêneros do álbum' if gen else None
 if not gen:
  gen=[t['name'] for t in rg.get('tags') or [] if t.get('name') and (t.get('count') or 0)>0]
  fonte='MusicBrainz: tags do álbum' if gen else None
 if not gen and artist_cache_tags:
  gen=artist_cache_tags;fonte='MusicBrainz: tags do artista'
 url=None
 for rel in rg.get('relations') or []:
  res=((rel.get('url') or {}).get('resource')) or ''
  if rel.get('type') in ('wikidata','wikipedia') or 'wikidata.org' in res or 'wikipedia.org' in res:
   url=res;break
 r=rg.get('rating') or {}
 nota={'valor':r.get('value'),'votos':r.get('votes-count') or 0} if r.get('votes-count') else None
 return gen,fonte,url is not None,url,nota

def sinais_do_artista(client,artist_ids,base):
 """Para discos sem gênero da base: gêneros cadastrados no artista e link no Encyclopaedia Metallum."""
 achados=[];fonte=None;metallum=None
 for aid in artist_ids:
  try:a=client.mb('artist/'+aid,inc='genres+url-rels')
  except APIError:continue
  gen=[g['name'] for g in a.get('genres') or [] if g.get('name')]
  m=generos_na_base(gen,base)
  if m:
   achados+= [x for x in m if x not in achados];fonte='MusicBrainz: gêneros do artista'
  for rel in a.get('relations') or []:
   res=((rel.get('url') or {}).get('resource')) or ''
   if 'metal-archives.com' in res:metallum=res
 if not achados and metallum and 'Metal' in base.values():
  achados=['Metal'];fonte='Encyclopaedia Metallum (link no MusicBrainz)'
 return achados,fonte,metallum

def pontuacao_disco_do_dia(card):
 """Critério objetivo e visível para o "disco do dia": edições oficiais, relevância, nota e aniversário redondo."""
 import math
 ed=card.get('num_edicoes') or 0;nota=card.get('nota_mb') or {}
 pts=3*math.log2(1+ed)+(4 if card.get('relevancia_historica') else 0)
 if nota.get('valor') and nota.get('votos'):pts+=(nota['valor']-3)*min(nota['votos'],50)/10
 if card.get('redondo'):pts+=2
 if 'DATA INCERTA' in card.get('marcacoes',[]):pts-=1
 return round(pts,2)

def escolher_disco_do_dia(discos):
 if not discos:return None
 melhor=max(discos,key=lambda d:(pontuacao_disco_do_dia(d),d.get('num_edicoes') or 0,-(d.get('ano') or 0)))
 motivos=[]
 if melhor.get('num_edicoes'):motivos.append(f"{melhor['num_edicoes']} {'edição oficial' if melhor['num_edicoes']==1 else 'edições oficiais'} no MusicBrainz")
 if melhor.get('relevancia_historica'):motivos.append('página na Wikipedia/Wikidata')
 n=melhor.get('nota_mb') or {}
 if n.get('votos'):motivos.append(f"nota {n['valor']}/5 no MusicBrainz ({n['votos']} votos)")
 if melhor.get('redondo'):motivos.append(f"{melhor['idade']} anos")
 return {'id_projeto':melhor['id_projeto'],'pontuacao':pontuacao_disco_do_dia(melhor),'motivos':motivos,
         'criterio':'Maior pontuação do dia: 3×log2(1+edições oficiais) + 4 se tiver página na Wikipedia/Wikidata + (nota−3)×votos/10 (até 50 votos) + 2 se aniversário redondo − 1 se data incerta.'}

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
 return {'confirmados':0,'incluidos':len(discs),'por_grau':{'A':0,'B':0},'por_decada':{str(d):sum(d<=x['ano']<d+10 for x in discs) for d in range(1960,2020,10)},'por_pais':dict(collections.Counter(d['pais_lancamento'] for d in discs)),'por_tipo':dict(collections.Counter('ao_vivo' if 'AO VIVO' in (d['marcacoes'] or []) else 'estudio' for d in discs)),'candidatos_analisados':sum(c['candidatos'] or 0 for c in edition['cobertura']),'rejeitados_placeholder':None,'duracao_total_segundos':sum(d['duracao_segundos'] for d in discs if d['duracao_segundos'] is not None),'ate_35_min':sum(d['duracao_segundos'] is not None and d['duracao_segundos']<=2100 for d in discs),'acima_60_min':sum(d['duracao_segundos'] is not None and d['duracao_segundos']>3600 for d in discs)}

def buscar_ano(client,year,date,groups,scanned):
 target=dt.date(year,date.month,date.day).isoformat()
 hits=client.pages('release/','releases','count',query=search_query(target))
 selected=[r for r in hits if eligible(r.get('release-group',{})) and any(e.get('date')==target for e in (r.get('release-events') or [{'date':r.get('date')}]))]
 scanned[year]=sorted({r['release-group']['id'] for r in selected})
 for r in selected:groups.setdefault((r['release-group']['id'],target),r)

def generate(client,date,years=range(1960,2020),retry_waits=(),base=None):
 years=tuple(years);base=base if base is not None else carregar_base()
 edition={'meta':{'data':date.isoformat(),'data_extenso':None,'status':'SIMPLIFICADA','motivo_parcial':REASON,'versao_spec':'modo simples v2 — gêneros da lista do Gabriel + relevância histórica + incertos recuperados (Gabriel 2026-12-03)','gerada_em':dt.datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),'exemplo':False},'abertura':'Álbuns dos gêneros da lista do Gabriel e seus subgêneros, mais discos de relevância histórica (página na Wikipedia/Wikidata), segundo o MusicBrainz, com o Wikidata cobrindo discos que o MusicBrainz não data no dia (etiqueta DATA WIKIDATA), sem segunda verificação. Discos com data ou país incertos aparecem com etiqueta. Os demais lançamentos do dia estão em "Outros lançamentos".','cobertura':[],'discos':[],'outros':[],'historicos':[],'semanais':[],'nascidos_29_fev':[],'rankings':{},'destaques':[],'pendencias':[],'lacunas':[],'correcoes':[],'fontes_consultadas':['MusicBrainz API','Wikidata (datas de publicação)'],'fontes_inacessiveis':[]}
 groups={};scanned={};falhas={}
 for year in years:
  try:dt.date(year,date.month,date.day)
  except ValueError:scanned[year]=[];continue
  try:buscar_ano(client,year,date,groups,scanned)
  except APIError as e:scanned[year]=None;falhas[year]=str(e)
  print(json.dumps({'fase':'busca','ano':year,'candidatos':None if scanned[year] is None else len(scanned[year])}),flush=True)
 # Nenhum ano fica de fora por falha temporária: novas rodadas só dos anos que falharam.
 for espera in retry_waits:
  if not falhas:break
  time.sleep(espera)
  for year in sorted(falhas):
   try:buscar_ano(client,year,date,groups,scanned);falhas.pop(year)
   except APIError as e:falhas[year]=str(e)
   print(json.dumps({'fase':'nova_tentativa','ano':year,'ok':year not in falhas}),flush=True)
 failures=[{'fonte':'MusicBrainz '+str(y),'erro':e} for y,e in sorted(falhas.items())]
 # Wikidata: álbuns com data exata neste dia que o MusicBrainz não tem com data completa (ex.: Five Live Yardbirds).
 so_wd={};erro_wd={}
 try:wd=buscar_wikidata(client,date,years)
 except APIError as e:wd={};failures.append({'fonte':'Wikidata','erro':str(e)})
 ja={gid for gid,_ in groups}
 for (gid,target),qid in sorted(wd.items()):
  if gid in ja:continue
  ja.add(gid)
  try:rg_wd=client.mb('release-group/'+gid,inc='artist-credits')
  except APIError as e:rg_wd={'id':gid,'title':None,'primary-type':'Album'};erro_wd[gid]='Wikidata '+qid+': '+str(e)
  if not rg_wd.get('id'):rg_wd=dict(rg_wd,id=gid)
  if not eligible(rg_wd):continue
  groups[(gid,target)]={'release-group':rg_wd,'artist-credit':rg_wd.get('artist-credit',[])};so_wd[gid]=qid
  ano=int(target[:4])
  if scanned.get(ano) is not None:scanned[ano]=sorted(set(scanned[ano])|{gid})
 print(json.dumps({'fase':'wikidata','datas_no_wikidata':len(wd),'novos_candidatos':len(so_wd)}),flush=True)
 artist_ids=sorted({a['artist']['id'] for r in groups.values() for a in r.get('artist-credit',[]) if isinstance(a,dict) and a.get('artist',{}).get('id')})
 tags_artista={}
 for start in range(0,len(artist_ids),50):
  ids=artist_ids[start:start+50]
  try:
   result=client.pages('artist/','artists','count',query='arid:('+ ' OR '.join(ids)+')')
   for artist in result:
    if artist['id'] in ids:
     client.cache[MB+'artist/'+artist['id']+'?fmt=json']=artist
     tags_artista[artist['id']]=[t['name'] for t in artist.get('tags') or [] if t.get('name') and (t.get('count') or 0)>0]
  except APIError:pass
  print(json.dumps({'fase':'artistas','consultados':min(start+50,len(artist_ids)),'total':len(artist_ids)}),flush=True)
 for (gid,target),seed in groups.items():
  rg=seed['release-group'];artist=''.join(x.get('name','')+x.get('joinphrase','') for x in seed.get('artist-credit',[]))
  try:
   try:country=artist_country(client,seed.get('artist-credit',[]))
   except APIError:country=None
   if gid in erro_wd:raise APIError(erro_wd[gid])
   releases=client.pages('release','releases','release-count',**{'release-group':gid,'inc':'release-groups','status':'official'})
   originals,marcas,reason,historico=classificar_data(releases,country,target)
   if not originals and gid in so_wd:
    base_rel=edicao_mais_antiga(releases)
    if base_rel is None:raise APIError('Wikidata '+so_wd[gid]+' data o disco neste dia, mas o MusicBrainz não tem edições')
    originals=[base_rel];marcas=['DATA WIKIDATA']
    reason='data do Wikidata ('+so_wd[gid]+'); MusicBrainz: '+(reason or 'sem data completa')
   if not originals:
    raise APIError(reason)
   ids_artista=[a['artist']['id'] for a in seed.get('artist-credit',[]) if isinstance(a,dict) and a.get('artist',{}).get('id')]
   tags=[t for i in ids_artista for t in tags_artista.get(i,[])]
   generos,fonte_gen,importante,url_hist,nota=detalhes_grupo(client,gid,tags)
   if gid in so_wd:importante=True;url_hist=url_hist or 'https://www.wikidata.org/wiki/'+so_wd[gid]
   na_base=generos_na_base(generos,base)
   metallum=None
   if not na_base:
    extra,fonte_extra,metallum=sinais_do_artista(client,ids_artista,base)
    if extra:na_base=extra;fonte_gen=fonte_extra
   pais=country
   if not pais:
    codes=[c for e in (originals[0].get('release-events') or []) if e.get('date')==target for c in (e.get('area') or {}).get('iso-3166-1-codes',[])]
    pais=codes[0] if len(codes)==1 and codes[0] not in ('XW','XE') else None
   excluido_por=motivo_exclusao_genero(generos+tags,na_base)
   if excluido_por:
    edition['outros'].append({'artista':artist or None,'titulo':rg.get('title'),'data':target,'ano':int(target[:4]),'pais_lancamento':pais,'generos':generos[:4],'marcacoes':marcas,'mbid_release_group':gid,'motivo':'fora da lista principal por decisão do Gabriel: '+excluido_por})
    continue
   if not na_base and not importante:
    edition['outros'].append({'artista':artist or None,'titulo':rg.get('title'),'data':target,'ano':int(target[:4]),'pais_lancamento':pais,'generos':generos[:4],'marcacoes':marcas,'mbid_release_group':gid})
    continue
   card=make_card(client,rg,pais,target,originals[0],seed.get('artist-credit'))
   card['pais_artista']=country
   card['edicoes_originais_mesma_data']=[r['id'] for r in originals]
   card['marcacoes']=card['marcacoes']+marcas+([] if na_base else ['RELEVÂNCIA HISTÓRICA'])
   card['generos']=generos[:6];card['generos_fonte']=fonte_gen;card['generos_base']=na_base
   card['relevancia_historica']=importante;card['link_wikidata_wikipedia']=url_hist
   if metallum:card['link_metallum']=metallum
   card['num_edicoes']=len([r for r in releases if r.get('status')=='Official'])
   card['nota_mb']=nota
   if nota:card['notas']=[{'plataforma':'MusicBrainz','tipo':'publico','valor':nota['valor'],'escala':'5','num':nota['votos'],'data':date.isoformat()}]
   if marcas:card['conflitos']='; '.join({'DATA INCERTA':'há edição com data incompleta que pode ser anterior','DATA MUNDIAL':'usada a data do primeiro lançamento mundial','PAÍS INCERTO':'país do artista ausente ou artistas de países diferentes','DATA WIKIDATA':'o dia vem do Wikidata; o MusicBrainz não tem essa data completa'}[m] for m in marcas)
   if reason:card['conflitos']=((card.get('conflitos') or '')+'; '+reason).lstrip('; ')
   if gid in so_wd:
    card['data']=target;card['fontes_data']=card['fontes_data']+[{'nome':'Wikidata — data de publicação','classe':'T','url':'https://www.wikidata.org/wiki/'+so_wd[gid]}]
   card['idade']=date.year-int(target[:4]);card['redondo']=card['idade'] in (10,20,25,30,40,50,60)
   edition['discos'].append(card)
  except APIError as e:edition['pendencias'].append({'artista':artist or None,'titulo':rg.get('title'),'ano':int(target[:4]),'motivo':str(e),'proxima_fonte':None,'mbid_release_group':gid})
  print(json.dumps({'fase':'ficha','titulo':rg.get('title'),'incluidos':len(edition['discos']),'outros':len(edition['outros']),'pendentes':len(edition['pendencias'])},ensure_ascii=False),flush=True)
 discs=edition['discos'];discs.sort(key=lambda d:(d['data'],d['artista'] or '',d['id_projeto']))
 edition['outros'].sort(key=lambda d:(d['data'],d['artista'] or ''))
 for year in years:
  n=sum(d['ano']==year for d in discs);pending=sum(d['ano']==year for d in edition['pendencias']);outros=sum(d['ano']==year for d in edition['outros'])
  edition['cobertura'].append({'ano':year,'candidatos':None if scanned[year] is None else len(scanned[year]),'confirmados':0,'incluidos':n,'outros':outros,'pendentes':pending,'precisao_dia':None if scanned[year] is None else len(scanned[year]),'consulta_concluida':scanned[year] is not None})
 # Conferência: cada candidato termina em exatamente um lugar (lista, outros ou fora com motivo).
 ids_lista={d['id_projeto'][5:] for d in discs};ids_outros={o['mbid_release_group'] for o in edition['outros']};ids_fora={p['mbid_release_group'] for p in edition['pendencias']}
 todos={gid for gid,_ in groups}
 edition['meta']['conferencia']={'candidatos':len(groups),'na_lista':len(discs),'outros':len(edition['outros']),'fora_com_motivo':len(edition['pendencias']),
  'ok':len(groups)==len(discs)+len(edition['outros'])+len(edition['pendencias']) and (ids_lista|ids_outros|ids_fora)>={gid for gid in todos}}
 edition['disco_do_dia']=escolher_disco_do_dia(discs)
 # Camadas (clássicos / seus gêneros / arquivo) e disco do dia entre os clássicos.
 from camadas import aplicar_camadas
 aplicar_camadas(client,edition)
 edition['estatisticas']=statistics(edition)
 edition['estatisticas']['outros']=len(edition['outros'])
 edition['estatisticas']['recuperados_com_etiqueta']=sum(bool(set(d['marcacoes'])&{'DATA INCERTA','DATA MUNDIAL','PAÍS INCERTO'}) for d in discs)
 edition['estatisticas']['por_relevancia_historica']=sum('RELEVÂNCIA HISTÓRICA' in d['marcacoes'] for d in discs)
 edition['fontes_inacessiveis']=failures
 if any('coverartarchive.org' in x['url'] for x in client.events):edition['fontes_consultadas'].append('Cover Art Archive — metadados de capas')
 edition['lacunas']=[{'escopo':'Cobertura da API','descricao':'Sem garantia de exaustividade. A busca elimina intervalos que cobrem todos os dias do mês (ano/mês incompletos). Gêneros vêm das marcações do MusicBrainz, que faltam em muitos discos; discos sem gênero da lista entram na lista principal só se tiverem página na Wikipedia/Wikidata, senão vão para "Outros lançamentos". País é a área atual do artista no MusicBrainz. Não há confirmação A/B.','fontes_tentadas':['MusicBrainz API']}]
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
  client=Client();edition=generate(client,date,retry_waits=(30,120,300));out=write_edition(ROOT,edition,client.events)
  print(json.dumps({'diretorio':str(out),'estatisticas':edition['estatisticas'],'anos_com_falha':edition['meta']['anos_com_falha']},ensure_ascii=False))
  return 0 if edition['meta']['execucao_concluida'] else 2
if __name__=='__main__':raise SystemExit(main())
