import datetime as dt,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from edicao_do_dia import eligible,valid_date,event_dates,earliest,total_tracks,Client,APIError,write_edition,search_query,local_today,generate,make_card

def release(ident,date,country='BR'):
 return {'id':ident,'status':'Official','release-events':[{'date':date,'area':{'iso-3166-1-codes':[country]}}]}
class EditionTests(unittest.TestCase):
 def test_scope(self):
  self.assertTrue(eligible({'primary-type':'Album','secondary-types':['Live']}))
  for s in ['Compilation','Demo','Remix','DJ-mix','Soundtrack']:
   self.assertFalse(eligible({'primary-type':'Album','secondary-types':[s]}))
  self.assertFalse(eligible({'primary-type':'EP'}))
 def test_date_precision(self):
  self.assertFalse(valid_date('1967'));self.assertFalse(valid_date('1967-12'));self.assertFalse(valid_date('1967-02-29'));self.assertTrue(valid_date('1968-02-29'))
 def test_first_national_not_world(self):
  a=release('foreign','1967-11-01','US');b=release('original','1967-12-02');c=release('reissue','1970-12-02')
  originals,error=earliest([a,b,c],'BR','1967-12-02');self.assertIsNone(error);self.assertEqual([r['id'] for r in originals],['original'])
  self.assertFalse(earliest([a,b,c],'BR','1970-12-02')[0])
 def test_uncertain_earlier_blocks(self):
  for s in ['', '1967','1967-12']:
   self.assertFalse(earliest([release('x',s),release('y','1967-12-02')],'BR','1967-12-02')[0])
 def test_regional_event_used(self):
  r=release('r','1967-12-02');r['date']='1967-11-01';r['country']='US'
  self.assertEqual(event_dates(r,'BR'),['1967-12-02']);self.assertEqual(event_dates(r,'US'),[])
 def test_sum_all_discs_no_recording_fallback(self):
  r={'media':[{'track-count':1,'tracks':[{'length':100500}]},{'track-count':1,'tracks':[{'length':200500}]}]}
  self.assertEqual(total_tracks(r),(301,2,2));r['media'][1]['tracks'][0]={'recording':{'length':200000}}
  self.assertIsNone(total_tracks(r)[0])
 def test_pagination(self):
  c=Client()
  with patch.object(c,'mb',side_effect=[{'count':2,'releases':[{'id':'a'}]},{'count':2,'releases':[{'id':'b'}]}]):
   self.assertEqual(len(c.pages('release/','releases','count',query='x')),2)
  with patch.object(c,'mb',return_value={'count':3,'releases':[]}):
   with self.assertRaises(APIError):c.pages('release/','releases','count')
 def test_missing_enrichment_keeps_eligible_album(self):
  class Fake:
   def mb(self,*a,**kw):raise APIError('HTTP 503')
   def get(self,*a,**kw):return {}
  c=make_card(Fake(),{'id':'group','secondary-types':[]},'BR','1967-12-02',{'id':'original','title':'Título'},[{'name':'Artista'}])
  self.assertEqual(c['titulo'],'Título');self.assertEqual(c['artista'],'Artista')
  self.assertIsNone(c['duracao_segundos']);self.assertIsNone(c['capa'])
  self.assertEqual(c['erro_detalhes'],'HTTP 503')
 def test_search_partition_over_500(self):
  import re
  rows=[{'id':f'{i%16:x}{i:035x}'} for i in range(501)]
  c=Client()
  def mb(path,**kw):
   matches=re.findall(r'reid:([0-9a-f]+)\*',kw['query'])
   selected=[r for r in rows if not matches or r['id'].startswith(matches[-1])]
   self.assertLess(kw['offset'],500)
   return {'count':len(selected),'releases':selected[:100]}
  with patch.object(c,'mb',side_effect=mb) as call:
   self.assertEqual(len(c.pages('release/','releases','count',query='date:2016-12-02')),501)
   self.assertEqual(call.call_count,17)
 def test_incomplete_partition_is_error(self):
  c=Client()
  def mb(path,**kw):return {'count':0 if 'reid:' in kw['query'] else 501,'releases':[]}
  with patch.object(c,'mb',side_effect=mb):
   with self.assertRaises(APIError):c.pages('release/','releases','count',query='q')
 def test_html_embedded_data_escapes_scripts(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);(p/'template').mkdir();(p/'template/edicao.html').write_text('<script id="dados-edicao" type="application/json"></script>')
   data={'meta':{'data':'2026-12-02'},'titulo':'</script><script>alert(1)</script>'}
   out=write_edition(p,data,[]);self.assertEqual(json.loads((out/'edicao.json').read_text()),data)
   self.assertNotIn('</script><script>alert', (out/'index.html').read_text())
 def test_rate_limit_and_contact(self):
  from types import SimpleNamespace
  c=Client()
  with patch('edicao_do_dia.time.monotonic',return_value=100),patch('edicao_do_dia.time.sleep') as sleep,patch('edicao_do_dia.subprocess.run',return_value=SimpleNamespace(stdout='{}\n200',returncode=0,stderr='')) as run:
   c.get('https://musicbrainz.org/ws/2/x');c.get('https://musicbrainz.org/ws/2/y')
   self.assertGreaterEqual(sleep.call_args.args[0],1.0);self.assertIn('AniversariosDeAlbums/4.0 (https://github.com/Moralezao)',run.call_args.args[0])
 def test_local_date_near_utc_midnight(self):
  self.assertEqual(local_today(dt.datetime(2026,12,2,2,0,tzinfo=dt.timezone.utc)),dt.date(2026,12,1))
 def test_recovery_queries_only_requested_year(self):
  import contextlib,io
  class Fake:
   cache={};events=[];queries=[]
   def pages(self,*args,**kw):
    self.queries.append(kw['query']);return []
  client=Fake()
  with contextlib.redirect_stdout(io.StringIO()):data=generate(client,dt.date(2026,12,2),years=[2016])
  self.assertEqual(len(client.queries),1)
  self.assertIn('2016-12-02',client.queries[0])
  self.assertEqual(data['meta']['anos_consultados'],[2016])
  self.assertEqual([c['ano'] for c in data['cobertura']],[2016])
 def test_failure_is_not_zero_candidates(self):
  import contextlib,io
  class Fake:
   cache={};events=[]
   def pages(self,*args,**kw):
    if '2016-12-02' in kw.get('query',''):raise APIError('falha simulada')
    return []
  with contextlib.redirect_stdout(io.StringIO()):data=generate(Fake(),dt.date(2026,12,2))
  self.assertEqual(data['meta']['status'],'SIMPLIFICADA')
  self.assertEqual(data['meta']['anos_com_falha'],[2016])
  self.assertIsNone(next(c for c in data['cobertura'] if c['ano']==2016)['candidatos'])
  self.assertEqual(data['estatisticas']['confirmados'],0)
if __name__=='__main__':unittest.main()
