import gzip,io,json,tarfile,tempfile,unittest
from pathlib import Path
from catalogo import db,precision,ingest,digest,export
class ImportTests(unittest.TestCase):
 def test_dates(self):
  for d,p in [('1967','ano'),('1967-12','mes'),('1968-02-29','dia'),('1967-02-29','desconhecida'),('1967-00-01','desconhecida')]:self.assertEqual(precision(d),p)
 def test_checksum_rejects_before_import(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);f=p/'x';f.write_text('x');c=db(p/'db')
   with self.assertRaises(ValueError):ingest(c,f,'discogs','https://example.invalid','bad',p/'log','test')
   self.assertEqual(c.execute('SELECT count(*) FROM imports').fetchone()[0],0)
 def test_idempotence_and_no_automatic_confirmation(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);f=p/'d.gz'
   with gzip.open(f,'wb') as z:z.write('<masters><master id="1"><title>日本語</title><year>1967</year><artists><artist><name>A</name></artist></artists></master></masters>'.encode())
   c=db(p/'db');args=(c,f,'discogs','https://example.invalid',digest(f),p/'log','test')
   ingest(*args);ingest(*args)
   self.assertEqual(c.execute('SELECT count(*) FROM discoveries').fetchone()[0],1)
   self.assertEqual(c.execute('SELECT title FROM discoveries').fetchone()[0],'日本語')
   self.assertEqual(export(c,p/'out')['confirmed'],0)
 def test_musicbrainz_world_date_not_national(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);f=p/'m.tar.xz';row={'id':'x','title':'Album','first-release-date':'1967-12-01','primary-type':'Album','artist-credit':[]}
   body=(json.dumps(row)+'\n').encode()
   with tarfile.open(f,'w:xz') as t:
    info=tarfile.TarInfo('mbdump/release-group');info.size=len(body);t.addfile(info,io.BytesIO(body))
   c=db(p/'db');ingest(c,f,'musicbrainz','https://example.invalid',digest(f),p/'log','test')
   self.assertEqual(c.execute('SELECT count(*) FROM candidates').fetchone()[0],0)
   self.assertFalse(export(c,p/'out')['national_dates_validated'])
 def test_releases_preserve_country_and_do_not_promote(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);f=p/'r.gz'
   with gzip.open(f,'wb') as z:z.write(b'<releases><release id="2"><title>T</title><released>1967-12-01</released><country>UK</country><master_id>1</master_id><formats><format name="Vinyl"><descriptions><description>Album</description><description>Reissue</description></descriptions></format></formats></release></releases>')
   c=db(p/'db');ingest(c,f,'discogs-releases','https://example.invalid',digest(f),p/'log','test')
   row=c.execute('SELECT raw_json FROM discoveries').fetchone();self.assertEqual(json.loads(row[0])['country'],'UK')
   self.assertEqual(c.execute('SELECT count(*) FROM candidates').fetchone()[0],0)
if __name__=='__main__':unittest.main()
