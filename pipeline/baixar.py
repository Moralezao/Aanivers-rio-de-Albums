"""Retoma downloads oficiais; só importa arquivos com SHA-256 conferido."""
import argparse,datetime as dt,json,subprocess,time
from pathlib import Path
from catalogo import digest
ROOT=Path(__file__).resolve().parents[1]
SOURCES={
 'musicbrainz':{'file':'release-group.tar.xz','url':'https://data.metabrainz.org/pub/musicbrainz/data/json-dumps/20261128-001001/release-group.tar.xz','sha256':'ce9e3a5abecff0a8faf9bf7d9914c7d58a6cdef2b90445205e8cd382df851606'},
 'discogs-masters':{'file':'discogs_masters.xml.gz','url':'https://data.discogs.com/?download=data%2F2026%2Fdiscogs_20261201_masters.xml.gz','sha256':'4243b6d393133f3c0867c5cd74cbae950140d20c9c08bd9be5c465ab099e40fb'},
 'discogs-releases':{'file':'discogs_releases.xml.gz','url':'https://data.discogs.com/?download=data%2F2026%2Fdiscogs_20261201_releases.xml.gz','sha256':'7e3325632e7b4ca0e14dc6b8208ee372f857f2c68fc3e6961d23e411309267bb'}}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',choices=SOURCES);p.add_argument('--cache',type=Path,required=True);p.add_argument('--seconds',type=int,default=300);p.add_argument('--restart',action='store_true',help='Reinicia o arquivo parcial; necessário se o servidor recusar ranges');a=p.parse_args();s=SOURCES[a.source];a.cache.mkdir(parents=True,exist_ok=True);f=a.cache/s['file'];start=time.monotonic()
 if f.exists() and digest(f)==s['sha256']:status='verified';code=0
 else:
  r=subprocess.run(['curl','-fL','--connect-timeout','20','--max-time',str(a.seconds),'-sS']+([] if a.restart else ['-C','-'])+[s['url'],'-o',str(f)])
  code=r.returncode;status='verified' if code==0 and digest(f)==s['sha256'] else 'partial_or_failed'
 event={'timestamp':dt.datetime.now(dt.timezone.utc).isoformat(),'source':a.source,'url':s['url'],'bytes':f.stat().st_size if f.exists() else 0,'status':status,'exit_code':code,'duration_ms':round((time.monotonic()-start)*1000),'expected_sha256':s['sha256']}
 with (ROOT/'dados/downloads.jsonl').open('a') as out:out.write(json.dumps(event)+'\n')
 print(json.dumps(event));raise SystemExit(0 if status=='verified' else 1)
