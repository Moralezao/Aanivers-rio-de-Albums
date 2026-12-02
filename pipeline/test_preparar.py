import datetime as dt,sqlite3,tempfile,unittest
from pathlib import Path
from preparar import janela,chaves_edicao,amostra,decisao,init_db
class PreparacaoTests(unittest.TestCase):
    def test_janela_virada_ano(self):
        j=janela(dt.date(2026,12,20));self.assertEqual(len(j),24);self.assertEqual(j[0],'2026-12-27');self.assertEqual(j[-1],'2027-01-19')
    def test_observancia(self):
        self.assertEqual(chaves_edicao(dt.date(2027,2,28)),['02-28','02-29'])
        self.assertEqual(chaves_edicao(dt.date(2028,2,28)),['02-28'])
        self.assertEqual(chaves_edicao(dt.date(2028,2,29)),['02-29'])
        self.assertEqual(chaves_edicao(dt.date(2100,2,28)),['02-28','02-29'])
    def test_amostra_reprodutivel(self):
        ids=[str(i) for i in range(101)]
        a=amostra(ids,'semente-de-teste');self.assertEqual(len(a),11);self.assertEqual(a,amostra(ids[::-1],'semente-de-teste'));self.assertEqual(len(set(a)),11)
        self.assertEqual(amostra([],'s'),[]);self.assertEqual(len(amostra(['x'],'s')),1)
        with self.assertRaises(ValueError):amostra(['x','x'],'s')
    def test_limites_sem_arredondamento(self):
        self.assertEqual(decisao(2,100),'corrigir_e_liberar')
        self.assertEqual(decisao(3,100),'revisar_e_ampliar')
        self.assertEqual(decisao(4,100),'revisao_integral')
        self.assertEqual(decisao(1,1),'revisao_integral')
        self.assertEqual(decisao(0,0),'sem_universo')
        self.assertEqual(decisao(0,10,False),'pendente')
    def test_banco_idempotente(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.sqlite3';init_db(p);init_db(p)
            with sqlite3.connect(p) as c:
                self.assertEqual(c.execute('SELECT COUNT(*) FROM calendar_days').fetchone()[0],366)
                self.assertEqual(c.execute("SELECT state FROM calendar_days WHERE day_key='02-29'").fetchone()[0],'nao_investigado')
                self.assertEqual(c.execute('SELECT COUNT(*) FROM audit_batches').fetchone()[0],0)
if __name__=='__main__':unittest.main()
