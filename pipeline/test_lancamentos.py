"""Testes dos lançamentos da semana (decisão do Gabriel, 03/12/2026)."""
import contextlib, datetime as dt, io, unittest
from lancamentos_da_semana import gerar_semana, ultima_sexta, primeiro_lancamento_na_semana

FIM = dt.date(2026, 12, 4)       # sexta
INICIO = dt.date(2026, 11, 28)   # sábado


class FakeClient:
    def __init__(self):
        self.cache = {}; self.events = []

    def pages(self, path, key, count_key, **kw):
        if path == 'release/':
            if '2026-12-02' not in kw['query']:
                return []
            def r(gid, tipo='Album', sec=None):
                return {'id': 'rel-' + gid, 'date': '2026-12-02',
                        'release-events': [{'date': '2026-12-02', 'area': {'iso-3166-1-codes': ['US']}}],
                        'release-group': {'id': gid, 'title': gid.title(), 'primary-type': tipo, 'secondary-types': sec or []},
                        'artist-credit': [{'name': 'Artista ' + gid, 'artist': {'id': 'art-' + gid}}]}
            return [r('metal'), r('famoso'), r('obscuro'), r('reedicao'), r('ep', 'EP'), r('single', 'Single'),
                    r('coletanea', 'Album', ['Compilation']), r('aovivo', 'Album', ['Live'])]
        if path == 'artist/':
            return []
        raise AssertionError(path)

    def mb(self, path, **kw):
        if path.startswith('release-group/'):
            gid = path.split('/')[1]
            return {'metal': {'first-release-date': '2026-12-02', 'genres': [{'name': 'death metal'}]},
                    'famoso': {'first-release-date': '2026-12-02', 'genres': [{'name': 'christmas music'}]},
                    'obscuro': {'first-release-date': '2026-12-02', 'genres': []},
                    'reedicao': {'first-release-date': '1994-05-10', 'genres': [{'name': 'grunge'}]},
                    'aovivo': {'first-release-date': '2026-12-02', 'genres': [{'name': 'jazz'}]}}[gid]
        if path.startswith('artist/'):
            if path.split('/')[1] == 'art-famoso':
                return {'relations': [{'type': 'wikidata', 'url': {'resource': 'https://www.wikidata.org/wiki/Q9'}}]}
            return {'relations': []}
        if path.startswith('release/'):
            return {'id': path.split('/')[1], 'title': 'T', 'media': []}
        raise AssertionError(path)

    def get(self, url, missing_ok=False):
        return {}


class LancamentosTests(unittest.TestCase):
    def test_ultima_sexta(self):
        self.assertEqual(ultima_sexta(dt.date(2026, 12, 4)), FIM)   # sexta
        self.assertEqual(ultima_sexta(dt.date(2026, 12, 3)), dt.date(2026, 11, 27))  # quinta

    def test_reedicao_detectada_pela_data_do_album(self):
        self.assertEqual(primeiro_lancamento_na_semana('1994-05-10', INICIO, FIM), (False, False))
        self.assertEqual(primeiro_lancamento_na_semana('2026-12-02', INICIO, FIM), (True, False))
        self.assertEqual(primeiro_lancamento_na_semana('2026-12', INICIO, FIM), (True, True))
        self.assertEqual(primeiro_lancamento_na_semana('2025', INICIO, FIM), (False, True))

    def test_semana(self):
        with contextlib.redirect_stdout(io.StringIO()):
            E = gerar_semana(FakeClient(), FIM)
        principais = {d['id_projeto']: d for d in E['discos']}
        self.assertEqual(set(principais), {'mbrg-metal', 'mbrg-famoso', 'mbrg-aovivo'})
        self.assertIn('ARTISTA RELEVANTE', principais['mbrg-famoso']['marcacoes'])
        self.assertIn('AO VIVO', principais['mbrg-aovivo']['marcacoes'])
        self.assertEqual([o['mbid_release_group'] for o in E['outros']], ['obscuro'])
        self.assertEqual(E['estatisticas']['reedicoes_descartadas'], 1)   # EP, single e coletânea nem chegam a ser candidatos
        self.assertEqual(E['meta']['periodo'], {'inicio': '2026-11-28', 'fim': '2026-12-04'})
        self.assertEqual(len(E['cobertura']), 7)


if __name__ == '__main__':
    unittest.main()
