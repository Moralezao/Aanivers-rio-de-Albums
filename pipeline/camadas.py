#!/usr/bin/env python3
"""Camadas da edição: separa os clássicos do dia, os discos dos gêneros do Gabriel com algum sinal
e o arquivo (todo o resto), para a página mostrar primeiro o que importa (decisão do Gabriel, 04/12/2026).

Sinais objetivos, todos registrados na ficha:
- `wikipedias`: em quantos projetos Wikimedia o álbum tem página (sitelinks do Wikidata);
- `num_edicoes`: edições oficiais no MusicBrainz;
- nota e votos do MusicBrainz; link do Metal Archives.

Uso avulso (reclassifica edições já geradas, sem refazer a busca no MusicBrainz):
    python3 pipeline/camadas.py edicoes/2026-12-04 lancamentos/2026-12-04
"""
import json, math, sys
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edicao_do_dia import Client, APIError, WD, ROOT, FICAM, norm_genero  # noqa: E402
import re  # noqa: E402

# Limiar de "clássico" por época: discos antigos têm menos páginas na internet, então o limiar é menor.
LIMIARES = ((1990, 3, 5), (2000, 5, 8), (9999, 8, 10))  # (ano até, wikipedias, edições)
SINAL_GENEROS = {'wikipedias': 2, 'edicoes': 4, 'votos': 2}
CRITERIO = ('Clássico: página em 3+ Wikipedias ou 5+ edições oficiais (antes de 1990); 5+ ou 8+ (anos 90); '
            '8+ ou 10+ (2000 em diante); ou nota 3,5+ com 10+ votos no MusicBrainz. '
            'Pop do Leste Asiático (Japão, Coreia, China, Taiwan, Hong Kong) fica no arquivo, salvo rock, metal, jazz, noise, punk, experimental e afins, ou 10+ Wikipedias. '
            'Seus gêneros: gênero da sua lista e algum sinal (2+ Wikipedias, 4+ edições, 2+ votos, Metal Archives; '
            'antes de 1990 basta um sinal qualquer). Reedições com outro ano no Wikidata vão para o arquivo.')


def qid_da_ficha(card):
    url = card.get('link_wikidata_wikipedia') or ''
    return url.rsplit('/', 1)[-1] if 'wikidata.org/wiki/Q' in url else None


def notoriedade_wikidata(client, qids, lote=150):
    """{QID: (sitelinks, ano mais antigo de publicação ou None)}. Falha de rede vira APIError."""
    qids = sorted({q for q in qids if q and q.startswith('Q') and q[1:].isdigit()})
    info = {}
    for i in range(0, len(qids), lote):
        valores = ' '.join('wd:' + q for q in qids[i:i + lote])
        sparql = ('SELECT ?item ?n (MIN(YEAR(?d)) AS ?ano) WHERE { VALUES ?item { ' + valores + ' } '
                  '?item wikibase:sitelinks ?n . OPTIONAL { ?item wdt:P577 ?d } } GROUP BY ?item ?n')
        obj = client.get(WD + '?' + urlencode({'format': 'json', 'query': sparql}))
        for b in ((obj or {}).get('results') or {}).get('bindings') or []:
            if 'n' not in b or 'item' not in b:
                continue
            q = b['item']['value'].rsplit('/', 1)[-1]
            ano = (b.get('ano') or {}).get('value')
            info[q] = (int(b['n']['value']), int(ano) if ano and ano.lstrip('-').isdigit() else None)
    return info


def limiar(ano):
    for ate, w, e in LIMIARES:
        if (ano or 0) < ate:
            return w, e
    return LIMIARES[-1][1:]


# Pop do Leste Asiático (Gabriel, 05/12: "tem disco japonês demais ainda"): só fica na página se for
# rock, metal, jazz, noise, punk, experimental e afins (lista FICAM) ou se for muito conhecido.
PAISES_ASIA = {'JP', 'KR', 'TW', 'HK', 'CN', 'MO'}
ESCRITA_ASIA = re.compile(r'[\u3040-\u30ff\u31f0-\u31ff\uac00-\ud7af\u4e00-\u9fff]')
WIKIPEDIAS_POP_ASIA = 10
POP_ASIA = {'singer songwriter', 'r and b soul funk', 'contemporary r and b', 'dance', 'funk', 'soft rock', 'jazz funk'}
FORTES_ASIA = ('metal', 'punk', 'core', 'noise', 'industrial', 'experimental', 'drone', 'doom', 'sludge', 'grunge', 'gaze',
               'kraut', 'post', 'prog', 'psych', 'hard rock', 'alternative rock', 'indie rock', 'garage', 'math rock', 'free jazz',
               'avant garde jazz', 'spiritual jazz', 'jazz rap', 'cool jazz', 'hard bop', 'jazz fusion')


def pop_asiatico(card):
    """True se o disco é de artista do Leste Asiático e não é de um gênero que o Gabriel quer manter."""
    asiatico = card.get('pais_lancamento') in PAISES_ASIA or bool(ESCRITA_ASIA.search((card.get('artista') or '') + (card.get('titulo') or '')))
    if not asiatico:
        return False
    gens = [norm_genero(g) for g in (card.get('generos_base') or [])]
    # Com algum gênero pop/cantor(a) junto, "Rock" ou "Jazz" genéricos não bastam: precisa de um gênero forte.
    if any(('pop' in g) or g in POP_ASIA for g in gens):
        return not any(any(f in g for f in FORTES_ASIA) and 'pop' not in g for g in gens)
    return not any(any(f in g for f in FICAM) for g in gens)


def camada_do_disco(card):
    """'classico', 'generos' ou 'arquivo', a partir dos sinais já gravados na ficha."""
    if card.get('suspeita_reedicao'):
        return 'arquivo'
    if pop_asiatico(card):
        return 'classico' if (card.get('wikipedias') or 0) >= WIKIPEDIAS_POP_ASIA else 'arquivo'
    w = card.get('wikipedias') or 0
    ed = card.get('num_edicoes') or 0
    nota = card.get('nota_mb') or {}
    votos = nota.get('votos') or 0
    tw, te = limiar(card.get('ano'))
    if w >= tw or ed >= te or (votos >= 10 and (nota.get('valor') or 0) >= 3.5):
        return 'classico'
    if not card.get('generos_base'):
        return 'arquivo'
    if (card.get('ano') or 0) < 1990:
        sinal = w >= 1 or ed >= 2 or votos >= 1 or card.get('link_metallum')
    else:
        sinal = (w >= SINAL_GENEROS['wikipedias'] or ed >= SINAL_GENEROS['edicoes']
                 or votos >= SINAL_GENEROS['votos'] or card.get('link_metallum'))
    return 'generos' if sinal else 'arquivo'


def pontuacao(card):
    """Ordem dentro das camadas e escolha do disco do dia."""
    ed = card.get('num_edicoes') or 0
    w = card.get('wikipedias') or 0
    nota = card.get('nota_mb') or {}
    pts = 3 * math.log2(1 + ed) + 3 * math.log2(1 + w)
    if nota.get('valor') and nota.get('votos'):
        pts += (nota['valor'] - 3) * min(nota['votos'], 50) / 10
    if card.get('redondo'):
        pts += 2
    if 'DATA INCERTA' in (card.get('marcacoes') or []):
        pts -= 1
    return round(pts, 2)


def disco_do_dia(classicos):
    if not classicos:
        return None
    m = max(classicos, key=lambda d: (pontuacao(d), d.get('wikipedias') or 0, -(d.get('ano') or 0)))
    motivos = []
    if m.get('wikipedias'):
        motivos.append(f"página em {m['wikipedias']} {'Wikipedia' if m['wikipedias'] == 1 else 'Wikipedias'}")
    if m.get('num_edicoes'):
        motivos.append(f"{m['num_edicoes']} {'edição oficial' if m['num_edicoes'] == 1 else 'edições oficiais'} no MusicBrainz")
    n = m.get('nota_mb') or {}
    if n.get('votos'):
        motivos.append(f"nota {n['valor']}/5 no MusicBrainz ({n['votos']} votos)")
    if m.get('redondo'):
        motivos.append(f"{m['idade']} anos")
    return {'id_projeto': m['id_projeto'], 'pontuacao': pontuacao(m), 'motivos': motivos,
            'criterio': 'Maior pontuação entre os clássicos: 3×log2(1+edições oficiais) + 3×log2(1+Wikipedias) '
                        '+ (nota−3)×votos/10 (até 50 votos) + 2 se aniversário redondo − 1 se data incerta.'}


def camada_lancamento(card):
    """Lançamentos da semana: o álbum ainda não tem edições nem Wikipedia; vale a presença do artista.
    Destaque: artista com página em 5+ Wikipedias (15+ se o disco estiver fora dos seus gêneros)."""
    w = card.get('wikipedias_artista') or 0
    tem_base = bool(card.get('generos_base'))
    if pop_asiatico(card):
        return 'classico' if w >= 15 else 'arquivo'
    if w >= 15 or (tem_base and w >= 5):
        return 'classico'
    return 'generos' if tem_base else 'arquivo'


def artistas_da_ficha(client, card):
    if card.get('artistas_mbid') is not None:
        return card['artistas_mbid']
    try:
        r = client.mb('release/' + card['mbid_release'], inc='artist-credits')
    except (APIError, KeyError):
        return []
    card['artistas_mbid'] = [a['artist']['id'] for a in r.get('artist-credit') or [] if isinstance(a, dict) and (a.get('artist') or {}).get('id')]
    return card['artistas_mbid']


def notoriedade_artistas(client, mbids, lote=150):
    """{MBID do artista: sitelinks do item do Wikidata ligado por P434}."""
    mbids = sorted({m for m in mbids if m and len(m) == 36})
    info = {}
    for i in range(0, len(mbids), lote):
        valores = ' '.join('"' + m + '"' for m in mbids[i:i + lote])
        sparql = 'SELECT ?mb ?n WHERE { VALUES ?mb { ' + valores + ' } ?a wdt:P434 ?mb ; wikibase:sitelinks ?n . }'
        obj = client.get(WD + '?' + urlencode({'format': 'json', 'query': sparql}))
        for b in ((obj or {}).get('results') or {}).get('bindings') or []:
            if 'mb' in b and 'n' in b:
                info[b['mb']['value']] = max(info.get(b['mb']['value'], 0), int(b['n']['value']))
    return info


def aplicar_camadas(client, edition):
    """Grava `wikipedias`, `suspeita_reedicao` e `camada` em cada ficha; recalcula o disco do dia."""
    discos = edition.get('discos') or []
    lancamentos = (edition.get('meta') or {}).get('tipo') == 'lancamentos'
    if lancamentos:
        edition.setdefault('camadas', {})
    if not lancamentos:
        try:
            info = notoriedade_wikidata(client, [qid_da_ficha(d) for d in discos]) if hasattr(client, 'get') else {}
        except APIError as e:
            info = {}
            edition.setdefault('fontes_inacessiveis', []).append({'fonte': 'Wikidata (Wikipedias por álbum)', 'erro': str(e)[:160]})
        for d in discos:
            n, ano_wd = info.get(qid_da_ficha(d), (0, None))
            d['wikipedias'] = n
            d['suspeita_reedicao'] = bool(ano_wd and d.get('ano') and ano_wd < d['ano'] - 1)
            if d['suspeita_reedicao']:
                d['conflitos'] = ((d.get('conflitos') or '') + f'; o Wikidata data o álbum original em {ano_wd} (esta ficha parece reedição)').lstrip('; ')
            d['camada'] = camada_do_disco(d)
        if 'Wikidata (Wikipedias por álbum)' not in edition.get('fontes_consultadas', []):
            edition.setdefault('fontes_consultadas', []).append('Wikidata (Wikipedias por álbum)')
    else:
        try:
            ids = {d.get('id_projeto'): artistas_da_ficha(client, d) for d in discos} if hasattr(client, 'get') else {}
            info = notoriedade_artistas(client, [m for v in ids.values() for m in v]) if ids else {}
        except APIError as e:
            ids, info = {}, {}
            edition.setdefault('fontes_inacessiveis', []).append({'fonte': 'Wikidata (Wikipedias por artista)', 'erro': str(e)[:160]})
        for d in discos:
            d['wikipedias_artista'] = max([info.get(m, 0) for m in ids.get(d.get('id_projeto'), [])] or [0])
            d['camada'] = camada_lancamento(d)
    for d in discos:
        d['pontuacao'] = pontuacao(d)
    contagem = {c: sum(d.get('camada') == c for d in discos) for c in ('classico', 'generos', 'arquivo')}
    contagem['arquivo'] += len(edition.get('outros') or [])
    edition['camadas'] = dict(contagem, criterio=CRITERIO)
    if not lancamentos:
        classicos = [d for d in discos if d.get('camada') == 'classico'] or discos
        edition['disco_do_dia'] = disco_do_dia(classicos)
    return edition


def renderizar(pasta, E):
    """Regrava edicao.json e index.html da pasta com o template atual."""
    raw = json.dumps(E, ensure_ascii=False, indent=2) + '\n'
    template = (ROOT / 'template/edicao.html').read_text()
    marker = '<script id="dados-edicao" type="application/json"></script>'
    if template.count(marker) != 1:
        raise ValueError('Marcador único de dados não encontrado no template')
    html = template.replace(marker, '<script id="dados-edicao" type="application/json">' + raw.replace('<', '\\u003c') + '</script>')
    (pasta / 'edicao.json').write_text(raw)
    (pasta / 'index.html').write_text(html)


def main(args):
    so_html = '--so-html' in args
    pastas = [a for a in args if not a.startswith('--')]
    client = Client()
    for pasta in pastas:
        p = (ROOT / pasta).resolve()
        E = json.loads((p / 'edicao.json').read_text())
        if not so_html:
            aplicar_camadas(client, E)
        renderizar(p, E)
        print(json.dumps({'pasta': pasta, 'camadas': {k: v for k, v in (E.get('camadas') or {}).items() if k != 'criterio'}}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
