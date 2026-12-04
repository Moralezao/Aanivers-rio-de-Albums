# Modo SIMPLES

Decisão do Gabriel em 01/12/2026 substitui o plano de dumps. Não requer pip, PostgreSQL, servidor ou SQLite. Usa Python 3.9+ e curl já existentes. Os parciais e bancos antigos permanecem intocados, não são lidos pelo script. Nenhuma transferência estava ativa na conferência de processos desta rodada.

```sh
python3 pipeline/edicao_do_dia.py                 # hoje em America/Sao_Paulo
python3 pipeline/edicao_do_dia.py --data 2026-12-02
python3 -m unittest discover -s pipeline -v
```

Saídas: `edicoes/AAAA-MM-DD/edicao.json`, `index.html` (template com JSON embutido) e `execucao.json` (requisições/falhas). As capas são URLs retornadas pelo Cover Art Archive, não arquivos baixados. O processo não faz commit/push sozinho; a rodada Scheduled executa esses passos em seguida.

## Seleção e limites honestos

- Consulta os 60 anos, com paginação. Acima de 500 resultados de busca, divide por prefixos de MBID (campo reid), confere a união contra a contagem original e falha explicitamente se houver diferença; álbum de estúdio ou ao vivo (primary type Album e secondary types vazio/Live). Sem compilação, EP, single, demo, remix, DJ-mix ou outros tipos. Deduplica por release-group/data.
- MusicBrainz busca datas como intervalos: uma data só de ano também corresponde à consulta de um dia. A consulta elimina registros que cobrem todos os dias do mês; depois exige a data completa exata no JSON. Esse filtro pode omitir uma edição extraordinária com eventos explícitos em todos os dias do mês. Não há promessa de exaustividade; essa limitação aparece em lacunas.
- Resolve país pela área do artista (subáreas via relações part-of), ou country explícito na API; não usa idioma, nome ou selo para adivinhar. Artista sem país ou colaboração com países diferentes vai para pendências. A área atual do MusicBrainz não comprova a sede histórica na data do disco: limitação indicada em cada ficha e na abertura.
- Percorre todas as edições oficiais do release-group e eventos do país. Exige que a menor data completa nacional seja o aniversário; datas nacionais ausentes/parciais potencialmente anteriores impedem inclusão. Não usa a primeira data mundial para substituir a nacional.
- Empate entre edições no primeiro dia: MBID em ordem lexical para escolha determinística; lista todos os MBIDs empatados. Não prefere reedição posterior para preencher campos.
- Soma exclusivamente as durações de todas as faixas de todos os discos da edição selecionada, incluindo pregap quando registrado. Tempo ausente ou lista incompleta deixa duração null; não toma duração de outra gravação/edição. Somam-se milissegundos antes de converter para segundos.
- Falha no detalhamento de uma edição já elegível mantém o álbum, os dados básicos comprovados na API e campos de enriquecimento vazios, com erro registrado.
- Busca a capa frontal aprovada pelo CAA para essa edição. Sem capa/HTTP 404 → null; falha → null com erro registrado. Não busca capa de outra edição para preencher a ausência.
- Graus A/B não são atribuídos. Status sempre SIMPLIFICADA, motivo exato solicitado. Campos sem informação ficam null/listas vazias.
- Uma requisição de cada vez, intervalo mínimo 1,1 s entre inícios (também retentativas), User-Agent `AniversariosDeAlbums/4.0 (https://github.com/Moralezao)`. Até três tentativas de falhas temporárias com espera progressiva. Cache apenas em memória; lock de processo impede duas rodadas simultâneas neste checkout.
- Falha de consulta de um ano mantém candidatos null, registra ano/erro e devolve código 2 após salvar o resultado. Código 0 significa que a busca dos anos terminou, não que dados da API estão completos ou que houve verificação independente.

## Publicação diária

Rodada criada e conferida como ACTIVE no Scheduled do app em 01/12/2026, diariamente às 06h America/Sao_Paulo; identificador `anivers-rios-de-lbuns-edi-o-di-ria-s-6h`. A execução deve usar o checkout local, atualizar main apenas por fast-forward quando limpo, gerar a data local, conferir JSON/HTML, incluir só arquivos dessa edição, fazer commit `[codex] Edição simplificada AAAA-MM-DD` e push sem force. Se houver conflito, autenticação ausente ou erro, preservar trabalho e relatar. Nunca retomar dumps ou instalar pacotes. A execução depende do Mac/app e da rede estarem disponíveis; criar agenda não garante que uma rodada futura já foi executada.

Referência de campos e sintaxe de busca: https://musicbrainz.org/doc/MusicBrainz_API/Search. O limite de 500 foi observado como erro HTTP 400 no teste real, não presumido a partir da documentação.

## Modo simples v2 — decisão do Gabriel, 03/12/2026

- **Lista principal:** álbuns cujos gêneros no MusicBrainz (do álbum; se vazio, tags do álbum; se vazio, tags do artista) pertencem à lista de gêneros do Gabriel (`pipeline/generos_base.json`, 199 gêneros da coleção RYM) ou a subgêneros deles; ou álbuns com página na Wikipedia/Wikidata (etiqueta RELEVÂNCIA HISTÓRICA), mesmo sem gênero.
- **Outros lançamentos do dia:** elegíveis pela data, mas fora da base e sem relevância registrada. Resumidos (artista, título, ano, país, gêneros), para nada sumir sem registro.
- **Incertos recuperados, com etiqueta:** DATA INCERTA (há edição com data incompleta que pode ser anterior), DATA MUNDIAL (sem data nacional completa; usada a do primeiro lançamento mundial), PAÍS INCERTO (país do artista ausente ou artistas de países diferentes). Reedições continuam fora; data nacional posterior a um lançamento mundial nesta data vai para Discos históricos.
- **Sem cortes por limite:** até 5 tentativas por requisição e novas rodadas dos anos que falharem (após 30 s, 2 min e 5 min) antes de publicar. Se ainda falhar, o ano aparece listrado como "consulta falhou".
- **Na nuvem:** `.github/workflows/edicao.yml` gera qualquer data pelo GitHub Actions (Actions → "Edição do dia" → Run workflow).
- Subgêneros: igualdade, sufixo mais específico (ex.: "symphonic black metal" → Black Metal) ou raiz no fim da palavra (ex.: krautrock → Rock, deathcore → Hardcore). J-pop, K-pop e city pop contam como subgêneros de Pop, como no RYM.

## Acréscimos de 03/12/2026 (noite)

- **Disco do dia:** maior pontuação objetiva = 3×log2(1+edições oficiais) + 4 se tiver página na Wikipedia/Wikidata + (nota−3)×votos/10 no MusicBrainz (até 50 votos) + 2 se aniversário redondo − 1 se data incerta. A página mostra os motivos.
- **Cena underground:** antes de mandar um disco para "Outros", o gerador consulta os gêneros cadastrados no artista e o link no Encyclopaedia Metallum (que vale como Metal).
- **Filtro por gênero:** etiquetas clicáveis com os gêneros da lista presentes no dia. A busca também procura em "Outros lançamentos".
- **Lançamentos da semana:** `pipeline/lancamentos_da_semana.py` + `.github/workflows/lancamentos.yml`, toda sexta às 6h10 (São Paulo), sábado a sexta, só álbuns novos (estúdio e ao vivo; sem reedições, EPs, singles ou coletâneas). Resultado em `lancamentos/AAAA-MM-DD/`. Mesma base de gêneros; sem relevância histórica, vale "artista com página na Wikipedia/Wikidata" (ARTISTA RELEVANTE).
- **Simplicidade (pedido do Gabriel):** no modo simples, seções vazias não aparecem.
- **Anime, idol e K-pop (decisão do Gabriel, 03/12/2026, 22h45):** saem da lista principal e vão para "Outros", com o motivo. Ficam na principal se também forem de rock, metal, jazz, noise ou cena underground (ex.: idol + heavy metal). J-pop sem essas etiquetas continua. VTubers (hololive, Nijisanji) entram na mesma regra das idols (04/12, 00h).

## Acréscimos de 04/12/2026 (auditoria da edição de 4/12)

- **Wikidata como complemento de datas.** A auditoria mostrou clássicos que o MusicBrainz só data pelo ano (ex.: *Five Live Yardbirds*, 1964). O gerador agora consulta o Wikidata (álbuns com data de publicação de precisão de dia neste dia, com ID do MusicBrainz). Os que o MusicBrainz não trouxe entram como candidatos, com a etiqueta **DATA WIKIDATA** e a data do MusicBrainz anotada em "conflitos". Coletâneas e trilhas continuam fora (mesmo filtro de tipo). Se o Wikidata estiver fora do ar, a edição sai só com o MusicBrainz e a falha fica registrada.
- **Primeiro lançamento mundial entra na lista.** Quando o disco saiu primeiro em outro país e só depois no país do artista (ex.: *December's Children*, lançado só nos EUA em 1965), ele entra com **DATA MUNDIAL** em vez de ir para "Discos históricos".

## Site novo e camadas (Gabriel, 04/12/2026, 02h48)

Pedido: "o design do site tá muito ruim e pouco intuitivo"; "muito disco que não dou a mínima está dando lugar para discos realmente históricos". Escolhas do Gabriel: página com **clássicos + seus gêneros**, clássicos em **grade de capas**.

- `pipeline/camadas.py` grava em cada ficha `wikipedias` (sitelinks do Wikidata), `suspeita_reedicao` e `camada`:
  - **clássico**: 3+ Wikipedias ou 5+ edições (antes de 1990); 5+ ou 8+ (anos 90); 8+ ou 10+ (2000 em diante); ou nota 3,5+ com 10+ votos;
  - **seus gêneros**: gênero da lista e algum sinal (2+ Wikipedias, 4+ edições, 2+ votos, Metal Archives; antes de 1990, qualquer sinal);
  - **arquivo**: o resto, mais "Outros". Reedição detectada pelo ano do Wikidata vai para o arquivo.
  - Lançamentos da semana: destaque = artista em 5+ Wikipedias (15+ se fora dos seus gêneros).
- O disco do dia é escolhido entre os clássicos e passa a contar as Wikipedias.
- `template/edicao.html` foi reescrito: disco do dia, grade de clássicos, lista dos seus gêneros por década com filtro, arquivo recolhido com busca, ficha em janela com links para ouvir. Sem régua de cobertura, painéis e tabelas técnicas; conferência e critérios ficam no rodapé.
- Workflow **Camadas** reclassifica edições já geradas sem refazer a busca no MusicBrainz.
