"""Testes das regras do modo simples v2 (decisão do Gabriel, 03/12/2026)."""
import contextlib, datetime as dt, io, unittest
from edicao_do_dia import carregar_base, generos_na_base, classificar_data, generate, APIError

BASE = carregar_base()


def rel(ident, date, country):
    return {'id': ident, 'status': 'Official',
            'release-events': [{'date': date, 'area': {'iso-3166-1-codes': [country] if country else []}}]}


class GenerosTests(unittest.TestCase):
    def test_lista_tem_os_generos_do_gabriel(self):
        for g in ['metal', 'rock', 'hip hop', 'mpb', 'bossa nova', 'r and b', 'hardcore punk', 'classical']:
            self.assertIn(g, BASE)

    def test_subgeneros_por_sufixo_e_raiz(self):
        casos = {
            'symphonic black metal': 'Black Metal',
            'melodic death metal': 'Melodic Death Metal',
            'krautrock': 'Krautrock',
            'j-rock': None,  # termina em rock: deve cair em algum gênero da base
            'deathcore': None,
            'synthpop': 'Synthpop',
            'boom bap': 'Boom Bap',
            'rap': None,
            'progressive rock': 'Progressive Rock',
            'música popular brasileira': 'MPB',
        }
        for g, esperado in casos.items():
            achados = generos_na_base([g], BASE)
            self.assertTrue(achados, g)
            if esperado:
                self.assertIn(esperado, achados, g)

    def test_generos_fora_da_lista(self):
        for g in ['reggae', 'anime', 'soundtrack', 'christmas music', 'seen live']:
            self.assertEqual(generos_na_base([g], BASE), [], g)


class DataTests(unittest.TestCase):
    T = '1965-12-03'

    def test_nacional_exata(self):
        orig, marcas, motivo, hist = classificar_data([rel('a', self.T, 'GB')], 'GB', self.T)
        self.assertEqual([r['id'] for r in orig], ['a']); self.assertEqual(marcas, []); self.assertIsNone(motivo)

    def test_incerteza_nacional_recuperada_com_etiqueta(self):
        # Caso Rubber Soul: edição britânica com data só de mês não bloqueia mais.
        orig, marcas, motivo, _ = classificar_data([rel('a', self.T, 'GB'), rel('b', '1965-12', 'GB')], 'GB', self.T)
        self.assertTrue(orig); self.assertEqual(marcas, ['DATA INCERTA'])

    def test_primeiro_lancamento_mundial_entra_com_etiqueta(self):
        # Caso December's Children: banda britânica, disco lançado só nos EUA; edição britânica décadas depois.
        orig, marcas, motivo, hist = classificar_data([rel('us', self.T, 'US'), rel('uk', '2002-08-27', 'GB')], 'GB', self.T)
        self.assertEqual([r['id'] for r in orig], ['us']); self.assertEqual(marcas, ['DATA MUNDIAL'])
        self.assertIn('2002-08-27', motivo); self.assertFalse(hist)

    def test_reedicao_nao_entra(self):
        orig, _, motivo, hist = classificar_data([rel('o', '1964-05-01', 'GB'), rel('r', self.T, 'GB')], 'GB', self.T)
        self.assertFalse(orig); self.assertFalse(hist)

    def test_sem_data_nacional_usa_mundial(self):
        orig, marcas, _, _ = classificar_data([rel('x', self.T, 'XE')], 'DE', self.T)
        self.assertTrue(orig); self.assertEqual(marcas, ['DATA MUNDIAL'])

    def test_pais_desconhecido(self):
        orig, marcas, _, _ = classificar_data([rel('x', self.T, 'US')], None, self.T)
        self.assertTrue(orig); self.assertEqual(marcas, ['PAÍS INCERTO'])

    def test_mundial_anterior_exclui(self):
        orig, _, motivo, _ = classificar_data([rel('x', '1965-11-01', 'US'), rel('y', self.T, 'XE')], 'DE', self.T)
        self.assertFalse(orig); self.assertIn('1965-11-01', motivo)


class FakeClient:
    """Simula a API: um disco de metal, um sem gênero mas com Wikidata, um sem nada e uma reedição."""
    def __init__(self, falhas_2016=0):
        self.cache = {}; self.events = []; self.falhas_2016 = falhas_2016

    def pages(self, path, key, count_key, **kw):
        if path == 'release/':
            if '2016-12-03' in kw['query'] and self.falhas_2016:
                self.falhas_2016 -= 1; raise APIError('HTTP 503 simulado')
            if '1984-12-03' not in kw['query']:
                return []
            def r(rg, title, artist):
                return {'id': 'rel-' + rg, 'date': '1984-12-03',
                        'release-events': [{'date': '1984-12-03', 'area': {'iso-3166-1-codes': ['US']}}],
                        'release-group': {'id': rg, 'title': title, 'primary-type': 'Album', 'secondary-types': []},
                        'artist-credit': [{'name': artist, 'artist': {'id': 'art-' + rg}}]}
            return [r('metal', 'Disco de Metal', 'Banda A'), r('wiki', 'Clássico Sem Gênero', 'Artista B'),
                    r('nada', 'Disco Obscuro', 'Artista C'), r('reed', 'Reedição', 'Artista D')]
        if path == 'artist/':
            return [{'id': 'art-' + g, 'country': 'US', 'tags': []} for g in ('metal', 'wiki', 'nada', 'reed')]
        if path == 'release':
            gid = kw['release-group']
            if gid == 'reed':
                return [{'id': 'orig', 'status': 'Official', 'release-events': [{'date': '1979-01-01', 'area': {'iso-3166-1-codes': ['US']}}]},
                        {'id': 'rel-reed', 'status': 'Official', 'release-events': [{'date': '1984-12-03', 'area': {'iso-3166-1-codes': ['US']}}]}]
            return [{'id': 'rel-' + gid, 'status': 'Official', 'release-events': [{'date': '1984-12-03', 'area': {'iso-3166-1-codes': ['US']}}]}]
        raise AssertionError(path)

    def mb(self, path, **kw):
        if path.startswith('artist/'):
            return {'country': 'US'}
        if path.startswith('release-group/'):
            gid = path.split('/')[1]
            return {'metal': {'genres': [{'name': 'thrash metal'}]},
                    'wiki': {'genres': [], 'relations': [{'type': 'wikidata', 'url': {'resource': 'https://www.wikidata.org/wiki/Q1'}}]},
                    'nada': {'genres': [{'name': 'christmas music'}]}}.get(gid, {})
        if path.startswith('release/'):
            return {'id': path.split('/')[1], 'title': 'T', 'media': []}
        raise AssertionError(path)

    def get(self, url, missing_ok=False):
        return {}


class GenerateTests(unittest.TestCase):
    def gerar(self, client, **kw):
        with contextlib.redirect_stdout(io.StringIO()):
            return generate(client, dt.date(2026, 12, 3), years=[1984, 2016], **kw)

    def test_principal_outros_e_exclusao(self):
        E = self.gerar(FakeClient())
        principais = {d['id_projeto']: d for d in E['discos']}
        self.assertIn('mbrg-metal', principais)
        self.assertIn('Thrash Metal', principais['mbrg-metal']['generos_base'])
        self.assertIn('mbrg-wiki', principais)
        self.assertIn('RELEVÂNCIA HISTÓRICA', principais['mbrg-wiki']['marcacoes'])
        self.assertEqual([o['mbid_release_group'] for o in E['outros']], ['nada'])
        self.assertEqual([p['mbid_release_group'] for p in E['pendencias']], ['reed'])
        self.assertEqual(E['estatisticas']['outros'], 1)

    def test_ano_que_falha_e_consultado_de_novo(self):
        E = self.gerar(FakeClient(falhas_2016=1), retry_waits=(0,))
        self.assertEqual(E['meta']['anos_com_falha'], [])
        self.assertTrue(E['meta']['execucao_concluida'])

    def test_falha_persistente_continua_visivel(self):
        E = self.gerar(FakeClient(falhas_2016=5), retry_waits=(0, 0))
        self.assertEqual(E['meta']['anos_com_falha'], [2016])




class SinaisExtrasTests(unittest.TestCase):
    def test_metallum_e_generos_do_artista(self):
        from edicao_do_dia import sinais_do_artista

        class C:
            def mb(self, path, **kw):
                return {'art-m': {'genres': [], 'relations': [{'url': {'resource': 'https://www.metal-archives.com/bands/x/1'}}]},
                        'art-g': {'genres': [{'name': 'shoegaze'}], 'relations': []}}[path.split('/')[1]]
        self.assertEqual(sinais_do_artista(C(), ['art-m'], BASE)[0], ['Metal'])
        self.assertEqual(sinais_do_artista(C(), ['art-g'], BASE)[0], ['Shoegaze'])

    def test_disco_do_dia_objetivo(self):
        from edicao_do_dia import escolher_disco_do_dia
        a = {'id_projeto': 'a', 'num_edicoes': 2, 'marcacoes': [], 'ano': 1990}
        b = {'id_projeto': 'b', 'num_edicoes': 60, 'relevancia_historica': True, 'redondo': True, 'idade': 60,
             'nota_mb': {'valor': 4.6, 'votos': 40}, 'marcacoes': [], 'ano': 1966}
        dd = escolher_disco_do_dia([a, b])
        self.assertEqual(dd['id_projeto'], 'b')
        self.assertTrue(any('60 edições' in m for m in dd['motivos']))


class ConferenciaTests(unittest.TestCase):
    def test_todo_candidato_contabilizado(self):
        with contextlib.redirect_stdout(io.StringIO()):
            E = generate(FakeClient(), dt.date(2026, 12, 3), years=[1984])
        c = E['meta']['conferencia']
        self.assertTrue(c['ok']); self.assertEqual(c['candidatos'], 4)
        self.assertEqual(c['na_lista'] + c['outros'] + c['fora_com_motivo'], 4)


class ExclusaoTests(unittest.TestCase):
    def test_anime_idol_kpop_saem_rock_metal_ficam(self):
        from edicao_do_dia import motivo_exclusao_genero
        self.assertEqual(motivo_exclusao_genero(['j-pop', 'idol'], generos_na_base(['j-pop'], BASE)), 'idol')
        self.assertEqual(motivo_exclusao_genero(['k-pop'], generos_na_base(['k-pop'], BASE)), 'k-pop')
        self.assertEqual(motivo_exclusao_genero(['anime'], []), 'anime')
        self.assertEqual(motivo_exclusao_genero(['virtual youtuber', 'hololive'], []), 'virtual youtuber')
        self.assertIsNone(motivo_exclusao_genero(['idol', 'heavy metal'], generos_na_base(['heavy metal'], BASE)))
        self.assertIsNone(motivo_exclusao_genero(['japanese', 'noise'], generos_na_base(['noise'], BASE)))
        self.assertIsNone(motivo_exclusao_genero(['j-pop'], generos_na_base(['j-pop'], BASE)))
        self.assertIsNone(motivo_exclusao_genero(['idiot rock'], generos_na_base(['idiot rock'], BASE)))


class EstatisticaTipoTests(unittest.TestCase):
    def test_ao_vivo_so_com_marcacao_ao_vivo(self):
        from edicao_do_dia import statistics
        base = dict(ano=1990, pais_lancamento='US', duracao_segundos=None)
        discs = [dict(base, marcacoes=['DATA MUNDIAL']), dict(base, marcacoes=['AO VIVO']), dict(base, marcacoes=[])]
        est = statistics({'discos': discs, 'cobertura': []})
        self.assertEqual(est['por_tipo'], {'estudio': 2, 'ao_vivo': 1})


class WikidataClient(FakeClient):
    """MusicBrainz sem data completa para 'yard' (só o ano); o Wikidata data o disco no dia."""
    def __init__(self, wd_erro=False):
        super().__init__(); self.wd_erro = wd_erro; self.urls = []

    def get(self, url, missing_ok=False):
        self.urls.append(url)
        if url.startswith('https://query.wikidata.org/'):
            if self.wd_erro:
                raise APIError('HTTP 503')
            return {'results': {'bindings': [
                {'item': {'value': 'http://www.wikidata.org/entity/Q2470820'}, 'date': {'value': '1984-12-03T00:00:00Z'}, 'rg': {'value': 'yard'}},
                {'item': {'value': 'http://www.wikidata.org/entity/Q9'}, 'date': {'value': '1984-12-03T00:00:00Z'}, 'rg': {'value': 'metal'}},
                {'item': {'value': 'http://www.wikidata.org/entity/Q8'}, 'date': {'value': '1984-12-03T00:00:00Z'}, 'rg': {'value': 'coletanea'}},
            ]}}
        return {}

    def pages(self, path, key, count_key, **kw):
        if path == 'release' and kw.get('release-group') == 'yard':
            return [{'id': 'yard-1964', 'status': 'Official', 'release-events': [{'date': '1984', 'area': {'iso-3166-1-codes': ['GB']}}]}]
        return super().pages(path, key, count_key, **kw)

    def mb(self, path, **kw):
        if path == 'release-group/yard' and kw.get('inc') == 'artist-credits':
            return {'id': 'yard', 'title': 'Five Live Yardbirds', 'primary-type': 'Album', 'secondary-types': ['Live'],
                    'artist-credit': [{'name': 'The Yardbirds', 'artist': {'id': 'a-yard', 'name': 'The Yardbirds'}}]}
        if path == 'release-group/coletanea' and kw.get('inc') == 'artist-credits':
            return {'id': 'coletanea', 'title': 'Hits', 'primary-type': 'Album', 'secondary-types': ['Compilation']}
        if path == 'release-group/yard':
            return {'genres': [{'name': 'blues rock'}]}
        return super().mb(path, **kw)


class WikidataTests(unittest.TestCase):
    def gerar(self, client):
        with contextlib.redirect_stdout(io.StringIO()):
            return generate(client, dt.date(2026, 12, 3), years=[1984])

    def test_disco_sem_dia_no_musicbrainz_entra_pelo_wikidata(self):
        E = self.gerar(WikidataClient())
        fichas = {d['id_projeto']: d for d in E['discos']}
        self.assertIn('mbrg-yard', fichas)
        y = fichas['mbrg-yard']
        self.assertIn('DATA WIKIDATA', y['marcacoes']); self.assertIn('AO VIVO', y['marcacoes'])
        self.assertEqual(y['data'], '1984-12-03'); self.assertTrue(y['relevancia_historica'])
        self.assertIn('Q2470820', y['conflitos'])
        # Já encontrado pelo MusicBrainz: não duplica. Coletânea: não é candidato.
        self.assertEqual(sum(d['id_projeto'] == 'mbrg-metal' for d in E['discos']), 1)
        self.assertNotIn('mbrg-coletanea', fichas)
        self.assertTrue(E['meta']['conferencia']['ok'])
        self.assertEqual(E['cobertura'][0]['candidatos'], E['meta']['conferencia']['candidatos'])

    def test_wikidata_fora_do_ar_nao_derruba_a_edicao(self):
        E = self.gerar(WikidataClient(wd_erro=True))
        self.assertIn('mbrg-metal', {d['id_projeto'] for d in E['discos']})
        self.assertTrue(E['meta']['conferencia']['ok'])

    def test_consulta_exige_precisao_de_dia(self):
        from edicao_do_dia import consulta_wikidata
        q = consulta_wikidata(dt.date(2026, 12, 4), [1964, 2019])
        self.assertIn('wikibase:timePrecision 11 .', q)
        self.assertIn('"1964-12-04T00:00:00Z"^^xsd:dateTime', q)


if __name__ == '__main__':
    unittest.main()


class CamadasTests(unittest.TestCase):
    def ficha(self, **kw):
        base = {'id_projeto': 'x', 'ano': 2005, 'num_edicoes': 1, 'wikipedias': 0, 'nota_mb': None,
                'generos_base': ['Rock'], 'marcacoes': [], 'suspeita_reedicao': False}
        base.update(kw)
        return base

    def test_classico_por_epoca(self):
        from camadas import camada_do_disco
        self.assertEqual(camada_do_disco(self.ficha(ano=1984, wikipedias=3)), 'classico')
        self.assertEqual(camada_do_disco(self.ficha(ano=2005, wikipedias=3)), 'generos')
        self.assertEqual(camada_do_disco(self.ficha(ano=2005, wikipedias=8)), 'classico')
        self.assertEqual(camada_do_disco(self.ficha(ano=2015, num_edicoes=10, generos_base=[])), 'classico')

    def test_generos_precisa_de_sinal(self):
        from camadas import camada_do_disco
        self.assertEqual(camada_do_disco(self.ficha()), 'arquivo')
        self.assertEqual(camada_do_disco(self.ficha(link_metallum='https://www.metal-archives.com/x')), 'generos')
        self.assertEqual(camada_do_disco(self.ficha(ano=1985, num_edicoes=2)), 'generos')
        self.assertEqual(camada_do_disco(self.ficha(num_edicoes=4, generos_base=[])), 'arquivo')

    def test_reedicao_vai_para_o_arquivo(self):
        from camadas import camada_do_disco
        self.assertEqual(camada_do_disco(self.ficha(ano=2015, wikipedias=16, suspeita_reedicao=True)), 'arquivo')

    def test_aplicar_camadas_usa_wikidata_e_escolhe_disco_do_dia(self):
        from camadas import aplicar_camadas

        class C:
            def get(self, url, missing_ok=False):
                return {'results': {'bindings': [
                    {'item': {'value': 'http://www.wikidata.org/entity/Q1'}, 'n': {'value': '40'}, 'ano': {'value': '1964'}},
                    {'item': {'value': 'http://www.wikidata.org/entity/Q2'}, 'n': {'value': '16'}, 'ano': {'value': '1979'}}]}}
        E = {'meta': {}, 'outros': [{}], 'discos': [
            self.ficha(id_projeto='a', ano=1964, link_wikidata_wikipedia='https://www.wikidata.org/wiki/Q1', num_edicoes=44),
            self.ficha(id_projeto='b', ano=2015, link_wikidata_wikipedia='https://www.wikidata.org/wiki/Q2', num_edicoes=28),
            self.ficha(id_projeto='c')]}
        aplicar_camadas(C(), E)
        camadas = {d['id_projeto']: d['camada'] for d in E['discos']}
        self.assertEqual(camadas, {'a': 'classico', 'b': 'arquivo', 'c': 'arquivo'})
        self.assertTrue(E['discos'][1]['suspeita_reedicao'])
        self.assertEqual(E['disco_do_dia']['id_projeto'], 'a')
        self.assertEqual(E['camadas']['arquivo'], 3)


class CamadasLancamentoTests(unittest.TestCase):
    def test_destaque_da_semana_pelo_artista(self):
        from camadas import camada_lancamento
        self.assertEqual(camada_lancamento({'wikipedias_artista': 6, 'generos_base': ['Rock']}), 'classico')
        self.assertEqual(camada_lancamento({'wikipedias_artista': 6, 'generos_base': []}), 'arquivo')
        self.assertEqual(camada_lancamento({'wikipedias_artista': 20, 'generos_base': []}), 'classico')
        self.assertEqual(camada_lancamento({'wikipedias_artista': 0, 'generos_base': ['Metal']}), 'generos')


class PopAsiaticoTests(unittest.TestCase):
    def ficha(self, **kw):
        base = {'id_projeto': 'x', 'ano': 1988, 'num_edicoes': 7, 'wikipedias': 2, 'nota_mb': None,
                'generos_base': ['Pop'], 'marcacoes': [], 'suspeita_reedicao': False, 'artista': 'Artista', 'titulo': 'Disco'}
        base.update(kw)
        return base

    def test_jpop_vai_para_o_arquivo(self):
        from camadas import camada_do_disco
        self.assertEqual(camada_do_disco(self.ficha(artista='中山美穂')), 'arquivo')
        self.assertEqual(camada_do_disco(self.ficha(pais_lancamento='JP', generos_base=['Pop Rock'])), 'arquivo')

    def test_rock_metal_e_muito_conhecido_ficam(self):
        from camadas import camada_do_disco
        self.assertEqual(camada_do_disco(self.ficha(artista='LOVEBITES', pais_lancamento='JP', generos_base=['Heavy Metal'])), 'classico')
        self.assertEqual(camada_do_disco(self.ficha(artista='宇多田ヒカル', wikipedias=12)), 'classico')
        self.assertEqual(camada_do_disco(self.ficha(artista='Asia', pais_lancamento='GB')), 'classico')


class PopAsiaticoFortesTests(unittest.TestCase):
    def test_pop_com_rock_generico_vai_para_o_arquivo(self):
        from camadas import pop_asiatico
        self.assertTrue(pop_asiatico({'artista': 'サイダーガール', 'generos_base': ['Rock', 'Pop']}))
        self.assertTrue(pop_asiatico({'artista': '松原みき', 'generos_base': ['Rock', 'Pop', 'Jazz']}))
        self.assertFalse(pop_asiatico({'artista': 'B’z', 'pais_lancamento': 'JP', 'generos_base': ['Hard Rock', 'Pop Rock']}))
        self.assertFalse(pop_asiatico({'artista': '横浜銀蝿', 'generos_base': ['Rock']}))
        self.assertFalse(pop_asiatico({'artista': '陰陽座', 'generos_base': ['Rock', 'Heavy Metal']}))
