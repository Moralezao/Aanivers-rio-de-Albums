import concurrent.futures,datetime as dt,json,subprocess,time
from pathlib import Path
urls=['https://data.metabrainz.org/pub/musicbrainz/data/json-dumps/','https://data.discogs.com/','https://musicbrainz.org/','https://www.discogs.com/','https://rateyourmusic.com/','https://www.albumoftheyear.org/','https://www.cdjapan.co.jp/','https://worldradiohistory.com/','https://bandcamp.com/','https://coverartarchive.org/','https://itunes.apple.com/search?term=music&entity=album&limit=1&country=BR','https://www.jazzdisco.org/']
def check(u):
 start=time.monotonic();r=subprocess.run(['curl','-L','--connect-timeout','10','--max-time','20','-sS','-o','/dev/null','-w','%{http_code}',u],capture_output=True,text=True)
 return {'url':u,'http_status':r.stdout,'exit_code':r.returncode,'error':r.stderr,'duration_ms':round((time.monotonic()-start)*1000),'timestamp':dt.datetime.now(dt.timezone.utc).isoformat(),'scope':'acesso HTTP apenas; não comprova leitura útil nem permissão de automação'}
if __name__=='__main__':
 results=list(concurrent.futures.ThreadPoolExecutor(max_workers=4).map(check,urls))
 p=Path(__file__).resolve().parents[1]/'auditoria/logs/fase0-evidencias/acessos.json';p.write_text(json.dumps(results,ensure_ascii=False,indent=2));print(json.dumps(results,ensure_ascii=False))
