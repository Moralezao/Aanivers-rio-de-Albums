#!/usr/bin/env python3
"""Lançamentos da semana (sábado a sexta) via MusicBrainz, com a mesma base de gêneros dos aniversários.

Decisão do Gabriel (03/12/2026): edição toda sexta, com os álbuns lançados de sábado a sexta.
Só álbuns novos (estúdio e ao vivo): sem reedições, EPs, singles, coletâneas, demos, remixes ou DJ-mix.
"""
import argparse, datetime as dt, json, time
from zoneinfo import ZoneInfo
from edicao_do_dia import (APIError, Client, MB, ROOT, eligible, search_query, carregar_base,
                           generos_na_base, make_card, statistics, valid_date, write_edition, local_today,
                           motivo_exclusao_genero)

DIAS = ['segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira', 'sábado', 'domingo']


def ultima_sexta(hoje):
    return hoje - dt.timedelta(days=(hoje.weekday() - 4) % 7)


def primeiro_lancamento_na_semana(frd, inicio, fim):
    """frd = first-release-date do álbum no MusicBrainz. Devolve (é novo?, data incerta?)."""
    if valid_date(frd):
        return inicio.isoformat() <= frd <= fim.isoformat(), False
    if not frd:
        return True, True  # sem data no grupo: vale a data da edição encontrada, com etiqueta
    # Data parcial (AAAA ou AAAA-MM): só é nova se o período parcial alcança a semana.
    if len(frd) == 4:
        return int(frd) in (inicio.year, fim.year), True
    if len(frd) == 7:
        return frd in (inicio.isoformat()[:7], fim.isoformat()[:7]), True
    return False, False


def artista_relevante(client, artist_ids):
    for aid in artist_ids:
        try:
            a = client.mb('artist/' + aid, inc='url-rels')
        except APIError:
            continue
        for rel in a.get('relations') or []:
            res = ((rel.get('url') or {}).get('resource')) or ''
            if rel.get('type') in ('wikidata', 'wikipedia') or 'wikidata.org' in res or 'wikipedia.org' in res:
                return res
    return None


def gerar_semana(client, fim, retry_waits=(), base=None):
    base = base if base is not None else carregar_base()
    inicio = fim - dt.timedelta(days=6)
    dias = [inicio + dt.timedelta(days=i) for i in range(7)]
    E = {'meta': {'tipo': 'lancamentos', 'data': fim.isoformat(), 'periodo': {'inicio': inicio.isoformat(), 'fim': fim.isoformat()},
                  'data_extenso': None, 'status': 'SIMPLIFICADA', 'motivo_parcial': 'fonte única: MusicBrainz, sem segunda verificação',
                  'versao_spec': 'lançamentos da semana — decisão Gabriel 2026-12-03',
                  'gerada_em': dt.datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(), 'exemplo': False},
         'abertura': ('Álbuns novos lançados de sábado a sexta, nos gêneros da lista do Gabriel e seus subgêneros, ou de artistas com página na '
                      'Wikipedia/Wikidata, segundo o MusicBrainz, sem segunda verificação. Sem reedições, EPs, singles ou coletâneas. '
                      'Os demais álbuns novos da semana estão em "Outros lançamentos".'),
         'cobertura': [], 'discos': [], 'outros': [], 'historicos': [], 'semanais': [], 'nascidos_29_fev': [], 'rankings': {},
         'destaques': [], 'pendencias': [], 'lacunas': [], 'correcoes': [], 'fontes_consultadas': ['MusicBrainz API'], 'fontes_inacessiveis': []}
    grupos = {}; varridos = {}; falhas = {}

    def buscar(dia):
        hits = client.pages('release/', 'releases', 'count', query=search_query(dia.isoformat()))
        alvo = dia.isoformat()
        sel = [r for r in hits if eligible(r.get('release-group', {}))
               and any(e.get('date') == alvo for e in (r.get('release-events') or [{'date': r.get('date')}]))]
        varridos[dia] = sorted({r['release-group']['id'] for r in sel})
        for r in sel:
            atual = grupos.get(r['release-group']['id'])
            if atual is None or alvo < atual[0]:
                grupos[r['release-group']['id']] = (alvo, r)

    for dia in dias:
        try:
            buscar(dia)
        except APIError as e:
            varridos[dia] = None; falhas[dia] = str(e)
        print(json.dumps({'fase': 'busca', 'dia': dia.isoformat(), 'candidatos': None if varridos[dia] is None else len(varridos[dia])}), flush=True)
    for espera in retry_waits:
        if not falhas:
            break
        time.sleep(espera)
        for dia in sorted(falhas):
            try:
                buscar(dia); falhas.pop(dia)
            except APIError as e:
                falhas[dia] = str(e)

    # Tags dos artistas em lote (para discos sem gênero no álbum).
    ids = sorted({a['artist']['id'] for _, r in grupos.values() for a in r.get('artist-credit', []) if isinstance(a, dict) and a.get('artist', {}).get('id')})
    tags_artista = {}
    for i in range(0, len(ids), 50):
        lote = ids[i:i + 50]
        try:
            for a in client.pages('artist/', 'artists', 'count', query='arid:(' + ' OR '.join(lote) + ')'):
                tags_artista[a['id']] = [t['name'] for t in a.get('tags') or [] if t.get('name') and (t.get('count') or 0) > 0]
        except APIError:
            pass

    reedicoes = 0
    for gid, (alvo, seed) in grupos.items():
        rg = seed['release-group']
        artista = ''.join(x.get('name', '') + x.get('joinphrase', '') for x in seed.get('artist-credit', []))
        ids_art = [a['artist']['id'] for a in seed.get('artist-credit', []) if isinstance(a, dict) and a.get('artist', {}).get('id')]
        try:
            g = client.mb('release-group/' + gid, inc='genres+tags+url-rels')
        except APIError as e:
            E['pendencias'].append({'artista': artista or None, 'titulo': rg.get('title'), 'ano': int(alvo[:4]), 'motivo': 'falha ao consultar o álbum: ' + str(e)[:80], 'proxima_fonte': None, 'mbid_release_group': gid})
            continue
        novo, incerta = primeiro_lancamento_na_semana(g.get('first-release-date') or '', inicio, fim)
        if not novo:
            reedicoes += 1
            continue
        generos = [x['name'] for x in g.get('genres') or [] if x.get('name')]
        fonte = 'MusicBrainz: gêneros do álbum' if generos else None
        if not generos:
            generos = [x['name'] for x in g.get('tags') or [] if x.get('name') and (x.get('count') or 0) > 0]
            fonte = 'MusicBrainz: tags do álbum' if generos else None
        if not generos:
            generos = [t for a in ids_art for t in tags_artista.get(a, [])]
            fonte = 'MusicBrainz: tags do artista' if generos else None
        na_base = generos_na_base(generos, base)
        excluido_por = motivo_exclusao_genero(generos + [t for x in ids_art for t in tags_artista.get(x, [])], na_base)
        if excluido_por:
            na_base = []
        relevante = None if (na_base or excluido_por) else artista_relevante(client, ids_art)
        codes = [c for e in (seed.get('release-events') or []) if e.get('date') == alvo for c in (e.get('area') or {}).get('iso-3166-1-codes', [])]
        pais = codes[0] if len(codes) == 1 and codes[0] not in ('XW', 'XE') else None
        marcas = (['AO VIVO'] if 'Live' in (rg.get('secondary-types') or []) else []) + (['DATA INCERTA'] if incerta else [])
        if not na_base and not relevante:
            E['outros'].append({'artista': artista or None, 'titulo': rg.get('title'), 'data': alvo, 'ano': int(alvo[:4]), 'pais_lancamento': pais,
                                'generos': generos[:4], 'marcacoes': marcas, 'mbid_release_group': gid})
            continue
        card = make_card(client, rg, pais, alvo, seed, seed.get('artist-credit'))
        card['marcacoes'] = marcas + ([] if na_base else ['ARTISTA RELEVANTE'])
        card['generos'] = generos[:6]; card['generos_fonte'] = fonte; card['generos_base'] = na_base
        card['link_wikidata_wikipedia'] = relevante
        card['artistas_mbid'] = ids_art
        card['idade'] = 0; card['redondo'] = False
        card['fontes_data'] = [{'nome': 'MusicBrainz — edição lançada nesta semana', 'classe': 'S', 'url': 'https://musicbrainz.org/release/' + seed['id']}]
        if incerta:
            card['conflitos'] = 'o MusicBrainz não registra a data completa do primeiro lançamento do álbum'
        E['discos'].append(card)
        print(json.dumps({'fase': 'ficha', 'titulo': rg.get('title'), 'incluidos': len(E['discos']), 'outros': len(E['outros'])}, ensure_ascii=False), flush=True)

    E['meta']['conferencia'] = {'candidatos': len(grupos), 'na_lista': len(E['discos']), 'outros': len(E['outros']),
                                'reedicoes': reedicoes, 'fora_com_motivo': len(E['pendencias']),
                                'ok': len(grupos) == len(E['discos']) + len(E['outros']) + reedicoes + len(E['pendencias'])}
    E['discos'].sort(key=lambda d: (d['data'], d['artista'] or '', d['id_projeto']))
    E['outros'].sort(key=lambda d: (d['data'], d['artista'] or ''))
    for dia in dias:
        iso = dia.isoformat()
        E['cobertura'].append({'dia': iso, 'dia_semana': DIAS[dia.weekday()], 'candidatos': None if varridos[dia] is None else len(varridos[dia]),
                               'incluidos': sum(d['data'] == iso for d in E['discos']), 'outros': sum(d['data'] == iso for d in E['outros']),
                               'consulta_concluida': varridos[dia] is not None})
    E['estatisticas'] = statistics(E)
    E['estatisticas'].update({'outros': len(E['outros']), 'reedicoes_descartadas': reedicoes,
                              'por_artista_relevante': sum('ARTISTA RELEVANTE' in d['marcacoes'] for d in E['discos'])})
    E['fontes_inacessiveis'] = [{'fonte': 'MusicBrainz ' + d.isoformat(), 'erro': e} for d, e in sorted(falhas.items())]
    if any('coverartarchive.org' in x['url'] for x in client.events):
        E['fontes_consultadas'].append('Cover Art Archive — metadados de capas')
    E['lacunas'] = [{'escopo': 'Cobertura da API', 'descricao': 'Depende do cadastro no MusicBrainz: discos grandes costumam aparecer antes do lançamento; discos pequenos podem ser cadastrados dias depois e ficar de fora desta edição. Sem garantia de exaustividade. Não há confirmação A/B.', 'fontes_tentadas': ['MusicBrainz API']}]
    E['meta']['execucao_concluida'] = not falhas
    E['meta']['dias_com_falha'] = [d.isoformat() for d in sorted(falhas)]
    from camadas import aplicar_camadas
    aplicar_camadas(client, E)
    return E


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fim', type=dt.date.fromisoformat, default=None, help='sexta-feira que fecha a semana (AAAA-MM-DD); padrão: a última sexta')
    a = p.parse_args()
    fim = a.fim or ultima_sexta(local_today())
    client = Client()
    E = gerar_semana(client, fim, retry_waits=(30, 120, 300))
    # write_edition grava em <raiz>/edicoes/<data>; para lançamentos, o resultado vai para lancamentos/<data>.
    import shutil, tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t); (tmp / 'template').mkdir(); shutil.copy(ROOT / 'template/edicao.html', tmp / 'template/edicao.html')
        gerado = write_edition(tmp, E, client.events)
        destino = ROOT / 'lancamentos' / fim.isoformat(); destino.mkdir(parents=True, exist_ok=True)
        for nome in ('edicao.json', 'index.html', 'execucao.json'):
            shutil.copy(gerado / nome, destino / nome)
    print(json.dumps({'diretorio': str(destino), 'estatisticas': E['estatisticas'], 'dias_com_falha': E['meta']['dias_com_falha']}, ensure_ascii=False))
    return 0 if E['meta']['execucao_concluida'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
