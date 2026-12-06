#!/usr/bin/env python3
"""Edição do dia, versão rápida (Gabriel, 05/12/2026: "pode ser um pouco mais rápido").

A versão anterior fazia de 4 a 5 consultas por disco (país, edições, gêneros, artista), umas 8 mil
por dia a 1 por segundo: quase 3 horas. Esta faz umas 100 consultas no total (poucos minutos):

1. MusicBrainz, busca de álbuns (release groups) pela data do PRIMEIRO lançamento do álbum,
   uma busca por ano: já traz título, artista, número de edições, tipo (ao vivo) e tags.
   O primeiro lançamento do álbum é a data de aniversário; reedições não entram, porque a
   data delas está dentro do mesmo álbum e é posterior.
2. MusicBrainz, artistas em lote: tags e país do artista.
3. Wikidata, em lote: em quantas Wikipedias cada álbum tem página; e álbuns que o Wikidata
   data neste dia mas o MusicBrainz só tem com o ano (etiqueta DATA WIKIDATA).
4. Camadas (clássicos / seus gêneros / arquivo), disco do dia e a página.

Capas: a do álbum no Cover Art Archive, carregada pela página (nenhuma consulta aqui).
"""
import argparse, calendar, collections, datetime as dt, json, re, sys, tempfile
from pathlib import Path
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edicao_do_dia import (Client, APIError, ROOT, WD, carregar_base, generos_na_base,  # noqa: E402
                           motivo_exclusao_genero, eligible, buscar_wikidata, local_today, valid_date)
from camadas import camada_do_disco, pontuacao, disco_do_dia, CRITERIO, renderizar  # noqa: E402

ANOS = range(1960, 2020)
REDONDOS = {10, 20, 25, 30, 40, 50, 60}


def consulta_dia(data):
    """Álbuns cujo primeiro lançamento é exatamente esta data (exclui datas só com ano ou mês)."""
    d = dt.date.fromisoformat(data)
    todos = ' AND '.join(f'firstreleasedate:{d.year:04}-{d.month:02}-{i:02}'
                         for i in range(1, calendar.monthrange(d.year, d.month)[1] + 1))
    return f'firstreleasedate:{data} AND primarytype:album AND NOT ({todos})'


def nome_artista(credito):
    return ''.join((c.get('name') or '') + (c.get('joinphrase') or '') for c in credito or [] if isinstance(c, dict))


def ids_artistas(credito):
    return [c['artist']['id'] for c in credito or [] if isinstance(c, dict) and (c.get('artist') or {}).get('id')]


def tags(obj):
    return [t['name'] for t in obj.get('tags') or [] if t.get('name') and (t.get('count') or 0) > 0]


def sitelinks_por_grupo(client, gids, lote=60, falhas=None):
    """{release group: (QID, nº de Wikipedias)} pelo ID do MusicBrainz no Wikidata (P436).
    Lotes de 60 IDs: o endereço da consulta fica abaixo do limite do servidor (414 com 200)."""
    gids = sorted(set(gids))
    info = {}
    for i in range(0, len(gids), lote):
        valores = ' '.join('"' + g + '"' for g in gids[i:i + lote])
        sparql = 'SELECT ?rg ?item ?n WHERE { VALUES ?rg { ' + valores + ' } ?item wdt:P436 ?rg ; wikibase:sitelinks ?n . }'
        try:
            obj = client.get(WD + '?' + urlencode({'format': 'json', 'query': sparql}))
        except APIError as e:
            if falhas is not None:
                falhas.append(str(e)[:160])
            continue
        for b in ((obj or {}).get('results') or {}).get('bindings') or []:
            if 'rg' in b and 'n' in b:
                rg, n = b['rg']['value'], int(b['n']['value'])
                if n >= info.get(rg, ('', -1))[1]:
                    info[rg] = (b['item']['value'].rsplit('/', 1)[-1], n)
    return info


def gerar(client, data, anos=ANOS, base=None):
    base = base or carregar_base()
    alvo = dt.date.fromisoformat(data)
    hoje = alvo.year
    E = {'meta': {'data': data, 'tipo': 'dia', 'status': 'SIMPLIFICADA',
                  'versao_spec': 'modo rápido — álbuns pela data do primeiro lançamento (Gabriel 2026-12-05)',
                  'gerada_em': dt.datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat()},
         'discos': [], 'outros': [], 'pendencias': [], 'cobertura': [],
         'fontes_consultadas': ['MusicBrainz API (álbuns e artistas)', 'Wikidata (Wikipedias e datas)'],
         'fontes_inacessiveis': []}
    falhas = []

    # 1) Álbuns do dia, ano a ano (uma ou duas consultas por ano).
    grupos = {}
    for ano in anos:
        try:
            dia = f'{ano:04}-{alvo.month:02}-{alvo.day:02}'
        except ValueError:
            continue
        if not valid_date(dia):
            continue
        try:
            achados = client.pages('release-group', 'release-groups', 'count', query=consulta_dia(dia))
        except APIError as e:
            falhas.append(ano)
            E['fontes_inacessiveis'].append({'fonte': f'MusicBrainz {ano}', 'erro': str(e)[:160]})
            E['cobertura'].append({'ano': ano, 'candidatos': None, 'incluidos': 0, 'consulta_concluida': False})
            continue
        n = 0
        for rg in achados:
            if rg.get('first-release-date') == dia and rg['id'] not in grupos:
                grupos[rg['id']] = (rg, dia, None)
                n += 1
        E['cobertura'].append({'ano': ano, 'candidatos': n, 'incluidos': 0, 'consulta_concluida': True})
        print(json.dumps({'fase': 'busca', 'ano': ano, 'albuns': n}), flush=True)

    # 2) Wikidata: álbuns com data exata neste dia que o MusicBrainz não data (só ano ou outra data).
    try:
        wd = buscar_wikidata(client, alvo, list(anos))
    except APIError as e:
        wd = {}
        E['fontes_inacessiveis'].append({'fonte': 'Wikidata (datas)', 'erro': str(e)[:160]})
    faltam = sorted({(g, d, q) for (g, d), q in wd.items() if g not in grupos})
    for i in range(0, len(faltam), 50):
        lote = faltam[i:i + 50]
        try:
            achados = client.pages('release-group', 'release-groups', 'count', query='rgid:(' + ' OR '.join(g for g, _, _ in lote) + ')')
        except APIError:
            continue
        por_id = {rg['id']: rg for rg in achados}
        for g, d, q in lote:
            if g in por_id:
                grupos[g] = (por_id[g], d, q)
    print(json.dumps({'fase': 'wikidata', 'albuns_so_no_wikidata': sum(1 for v in grupos.values() if v[2])}), flush=True)

    # 3) Artistas em lote: tags e país.
    artistas = {}
    ids = sorted({a for rg, _, _ in grupos.values() for a in ids_artistas(rg.get('artist-credit'))})
    for i in range(0, len(ids), 80):
        lote = ids[i:i + 80]
        try:
            for a in client.pages('artist/', 'artists', 'count', query='arid:(' + ' OR '.join(lote) + ')'):
                artistas[a['id']] = a
        except APIError as e:
            E['fontes_inacessiveis'].append({'fonte': 'MusicBrainz artistas', 'erro': str(e)[:160]})
    print(json.dumps({'fase': 'artistas', 'total': len(ids), 'encontrados': len(artistas)}), flush=True)

    # 4) Wikipedias por álbum.
    erros_wiki = []
    wiki = sitelinks_por_grupo(client, list(grupos), falhas=erros_wiki)
    if erros_wiki:
        E['fontes_inacessiveis'].append({'fonte': f'Wikidata (Wikipedias): {len(erros_wiki)} lote(s) sem resposta', 'erro': erros_wiki[0]})

    # 5) Fichas.
    fora_tipo = 0
    for gid, (rg, dia, qid_data) in sorted(grupos.items(), key=lambda kv: (kv[1][1], kv[1][0].get('title') or '')):
        ano = int(dia[:4])
        artista = nome_artista(rg.get('artist-credit'))
        if not eligible(rg):
            fora_tipo += 1
            E['pendencias'].append({'ano': ano, 'artista': artista, 'titulo': rg.get('title'), 'mbid_release_group': gid,
                                    'motivo': 'tipo: ' + ', '.join(rg.get('secondary-types') or [rg.get('primary-type') or '?'])})
            continue
        ids_a = ids_artistas(rg.get('artist-credit'))
        tags_album = tags(rg)
        tags_art = [t for a in ids_a for t in tags(artistas.get(a) or {})]
        generos = tags_album or tags_art
        na_base = generos_na_base(tags_album, base) or generos_na_base(tags_art, base)
        paises = {(artistas.get(a) or {}).get('country') for a in ids_a} - {None}
        qid, n_wiki = wiki.get(gid, (qid_data, 0))
        marcas = (['AO VIVO'] if 'Live' in (rg.get('secondary-types') or []) else []) + (['DATA WIKIDATA'] if qid_data else [])
        idade = hoje - ano
        ficha = {'id_projeto': 'mbrg-' + gid, 'mbid_release_group': gid, 'artista': artista, 'titulo': rg.get('title'),
                 'data': dia, 'ano': ano, 'idade': idade, 'redondo': idade in REDONDOS,
                 'pais_lancamento': paises.pop() if len(paises) == 1 else None,
                 'generos': generos, 'generos_base': na_base, 'marcacoes': marcas,
                 'num_edicoes': rg.get('count') or 0, 'wikipedias': n_wiki,
                 'link_wikidata_wikipedia': 'https://www.wikidata.org/wiki/' + qid if qid else None,
                 'link_metallum': None, 'nota_mb': None, 'suspeita_reedicao': False,
                 'conflitos': ('o dia vem do Wikidata (' + qid_data + '); o MusicBrainz não tem essa data completa') if qid_data else None}
        motivo = motivo_exclusao_genero(generos, na_base)
        if motivo:
            ficha['motivo'] = 'fora da lista principal: ' + motivo
            E['outros'].append(ficha)
            continue
        if not na_base and not n_wiki:
            E['outros'].append(ficha)
            continue
        if not na_base:
            ficha['marcacoes'].append('RELEVÂNCIA HISTÓRICA')
        ficha['camada'] = camada_do_disco(ficha)
        ficha['pontuacao'] = pontuacao(ficha)
        E['discos'].append(ficha)

    for c in E['cobertura']:
        c['incluidos'] = sum(1 for d in E['discos'] if d['ano'] == c['ano'])
    candidatos = len(grupos)
    E['meta']['anos_com_falha'] = falhas
    E['meta']['conferencia'] = {'candidatos': candidatos, 'na_lista': len(E['discos']), 'outros': len(E['outros']),
                                'fora_com_motivo': len(E['pendencias']),
                                'ok': candidatos == len(E['discos']) + len(E['outros']) + len(E['pendencias'])}
    contagem = collections.Counter(d['camada'] for d in E['discos'])
    E['camadas'] = {'classico': contagem['classico'], 'generos': contagem['generos'],
                    'arquivo': contagem['arquivo'] + len(E['outros']), 'criterio': CRITERIO}
    classicos = [d for d in E['discos'] if d['camada'] == 'classico'] or E['discos']
    E['disco_do_dia'] = disco_do_dia(classicos)
    E['estatisticas'] = {'por_decada': {str(x): sum(x <= d['ano'] < x + 10 for d in E['discos']) for x in range(1960, 2020, 10)}}
    return E


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', default=None, help='AAAA-MM-DD (padrão: hoje em São Paulo)')
    a = p.parse_args()
    data = a.data or local_today().isoformat()
    client = Client()
    E = gerar(client, data)
    pasta = ROOT / 'edicoes' / data
    pasta.mkdir(parents=True, exist_ok=True)
    renderizar(pasta, E)
    print(json.dumps({'data': data, 'conferencia': E['meta']['conferencia'], 'camadas': {k: v for k, v in E['camadas'].items() if k != 'criterio'},
                      'anos_com_falha': E['meta']['anos_com_falha'], 'consultas': len(client.events)}, ensure_ascii=False))
    return 2 if E['meta']['anos_com_falha'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
