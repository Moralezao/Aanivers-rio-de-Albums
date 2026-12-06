import contextlib, io, unittest
from edicao_rapida import gerar, consulta_dia
from edicao_do_dia import APIError

BASE = {'rock': 'Rock', 'thrash metal': 'Thrash Metal', 'metal': 'Metal', 'pop': 'Pop'}


def rg(i, titulo, data, artista='a1', count=1, tags=(), sec=()):
    return {'id': i, 'title': titulo, 'first-release-date': data, 'primary-type': 'Album', 'secondary-types': list(sec),
            'count': count, 'tags': [{'name': t, 'count': 1} for t in tags],
            'artist-credit': [{'name': 'Artista ' + artista, 'artist': {'id': artista}}]}


class Fake:
    def __init__(self, falha_ano=None):
        self.events = []; self.falha_ano = falha_ano

    def pages(self, path, key, count_key, **kw):
        q = kw['query']
        if path == 'release-group' and q.startswith('firstreleasedate:'):
            ano = int(q[17:21])
            if ano == self.falha_ano:
                raise APIError('HTTP 503')
            return {1985: [rg('thrash', 'Thrash!', '1985-12-05', count=3, tags=['thrash metal']),
                           rg('ano-so', 'Só ano', '1985', tags=['rock'])],
                    1990: [rg('coletanea', 'Hits', '1990-12-05', sec=['Compilation']),
                           rg('anime', 'OST', '1990-12-05', tags=['anime', 'pop']),
                           rg('obscuro', 'Ninguém', '1990-12-05', artista='a2')]}.get(ano, [])
        if path == 'release-group' and q.startswith('rgid:'):
            return [rg('wd', 'Do Wikidata', '1964', tags=['rock'], count=14, sec=['Live'])]
        if path == 'artist/':
            return [{'id': 'a1', 'country': 'US', 'tags': [{'name': 'rock', 'count': 2}]}, {'id': 'a2', 'tags': []}]
        return []

    def get(self, url, missing_ok=False):
        if 'P577' in url or 'timePrecision' in url:
            return {'results': {'bindings': [{'item': {'value': 'x/Q1'}, 'date': {'value': '1964-12-05T00:00:00Z'}, 'rg': {'value': 'wd'}}]}}
        return {'results': {'bindings': [{'rg': {'value': 'wd'}, 'item': {'value': 'x/Q1'}, 'n': {'value': '12'}},
                                         {'rg': {'value': 'thrash'}, 'item': {'value': 'x/Q2'}, 'n': {'value': '4'}}]}}


class EdicaoRapidaTests(unittest.TestCase):
    def gerar(self, **kw):
        with contextlib.redirect_stdout(io.StringIO()):
            return gerar(Fake(**kw), '2026-12-05', anos=[1964, 1985, 1990], base=BASE)

    def test_conferencia_e_camadas(self):
        E = self.gerar()
        ids = {d['mbid_release_group']: d for d in E['discos']}
        self.assertEqual(set(ids), {'thrash', 'wd'})
        self.assertEqual(ids['thrash']['generos_base'], ['Thrash Metal'])
        self.assertEqual(ids['thrash']['camada'], 'classico')            # 4 Wikipedias, antes de 1990
        self.assertIn('DATA WIKIDATA', ids['wd']['marcacoes']); self.assertIn('AO VIVO', ids['wd']['marcacoes'])
        self.assertEqual(ids['wd']['data'], '1964-12-05')
        self.assertEqual({o['mbid_release_group'] for o in E['outros']}, {'anime', 'obscuro'})
        self.assertEqual([p['mbid_release_group'] for p in E['pendencias']], ['coletanea'])
        self.assertTrue(E['meta']['conferencia']['ok'])
        self.assertEqual(E['meta']['conferencia']['candidatos'], 5)    # "Só ano" não é do dia
        self.assertEqual(E['disco_do_dia']['id_projeto'], 'mbrg-wd')

    def test_ano_com_falha_fica_registrado(self):
        E = self.gerar(falha_ano=1990)
        self.assertEqual(E['meta']['anos_com_falha'], [1990])
        self.assertTrue(E['meta']['conferencia']['ok'])

    def test_consulta_exclui_datas_imprecisas(self):
        q = consulta_dia('1985-12-05')
        self.assertTrue(q.startswith('firstreleasedate:1985-12-05 AND primarytype:album AND NOT ('))
        self.assertIn('firstreleasedate:1985-12-31', q)


if __name__ == '__main__':
    unittest.main()


class ParticaoTests(unittest.TestCase):
    def test_busca_de_albuns_acima_de_500_e_particionada(self):
        from edicao_do_dia import Client
        ids = [f'{d}{i:07x}-0000-0000-0000-000000000000' for d in '0123456789abcdef' for i in range(40)]

        class C(Client):
            def __init__(self):
                self.events = []
            def mb(self, path, **kw):
                q = kw['query']
                alvo = [i for i in ids if ' AND rgid:' not in q or i.startswith(q.rsplit('rgid:', 1)[1].rstrip('*'))]
                if len(alvo) > 500:
                    return {'release-groups': [], 'count': len(alvo)}
                off = kw.get('offset', 0)
                return {'release-groups': [{'id': i} for i in alvo[off:off + 100]], 'count': len(alvo)}
        rows = C().pages('release-group', 'release-groups', 'count', query='firstreleasedate:2019-12-06')
        self.assertEqual(len(rows), 640)
