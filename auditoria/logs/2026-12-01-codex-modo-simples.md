# Execução real — modo SIMPLES

Registro em 2026-12-01T23:31:20.411958-03:00. Decisão do Gabriel em 01/12/2026. Data da edição de teste: **02/12/2026**.

## Mudança de escopo

O fluxo ativo passou para Python + APIs MusicBrainz/Cover Art Archive, sem dumps, servidor ou banco grande. Não havia download de dump ativo na inspeção de processos; nenhum foi iniciado ou retomado. Nenhum pacote foi instalado. A antiga tarefa 0001 ficou **suspensa**, não concluída. `spec/` não foi alterada. AGENTS, CLAUDE, README e a tarefa antiga apontam para o modo vigente.

Parciais e base anterior preservados e sem uso, sob `/Users/hangar18/Documents/Codex/2026-12-01/referenced-chatgpt-conversation-this-is-an/`:

| Arquivo | Bytes conferidos |
|---|---:|
| `work/dumps/discogs_masters.xml.gz` | 638.692.861 |
| `work/dumps/discogs_releases.xml.gz` | 8.344.267.804 |
| `work/dumps/release-group.tar.xz` | 112.508.838 |
| `outputs/aniversarios-implementacao/dados/catalogo.sqlite3` | 1.196.294.144 |

Não estão sendo versionados dumps, bancos, imagens de capa nem arquivos locais de trabalho.

## Resultado observado

`edicoes/2026-12-02/edicao.json`, `index.html` e `execucao.json` foram gerados com dados reais da API. Status **SIMPLIFICADA**, motivo **fonte única: MusicBrainz, sem segunda verificação**. Confirmados A/B: **zero**.

| Década | Incluídos com fonte única |
|---|---:|
| 1960–1969 | 3 |
| 1970–1979 | 2 |
| 1980–1989 | 6 |
| 1990–1999 | 53 |
| 2000–2009 | 181 |
| 2010–2019 | 324 |
| **Total** | **569** |

- Candidatos analisados: 1860; pendências/exclusões: 1291.
- Anos com falha de busca ao final: [].
- Duração preenchida: 483; capa por URL: 361. Ausências permanecem vazias.
- Requisições registradas na edição: 3082; menor intervalo observado entre inícios de consultas MusicBrainz: 1.099 s (calculado dos tempos registrados, com arredondamento de milissegundos).
- Respostas HTTP registradas, incluindo retentativas: {'200': 2279, '503': 599, '400': 2, '404': 202}.

Motivos das pendências/exclusões:

- edições nacionais com data ausente/parcial podem anteceder a data candidata: 71.
- nenhum evento no país do artista nessa data na busca paginada: 800.
- país do artista ausente ou colaboração com países distintos: 356.
- data nacional anterior: 64.

## Falhas e recuperação

Uma execução preliminar foi interrompida para agrupar a consulta de artistas e reduzir requisições; não foi publicada. A rodada inicial completa produziu 455 incluídos, mas retornou código 2 porque 2016 falhou. A primeira recuperação simples repetiu o erro. Erro registrado: `HTTP 400, curl 0: {"error":"Must retrieve at most 500 search results, not 600.","help":"For usage, please see: https://musicbrainz.org/development/mmd"}`.

O gerador foi corrigido para particionar buscas acima de 500 resultados por prefixos disjuntos de MBID (reid), verificando a união contra a contagem do servidor. A recuperação então consultou só 2016 e preservou os outros 59 anos. O resultado final acima é o observado, sem transformar consultas ausentes em zeros. As tentativas HTTP anteriores permanecem em `execucao.json`.

Falhas transitórias HTTP 503 aparecem no registro, mesmo quando recuperadas. Falha no enriquecimento de um disco já elegível deixa campos vazios e erro registrado; não inventa faixas, duração ou capa.

## Verificação executada

- 25 testes unitários aprovados (incluindo os 10 testes anteriores do importador): tipos, datas, primeira edição nacional, precisão incompleta, duração de todos os discos, campos ausentes, paginação/partição, limites, fuso, falhas e escape do HTML.
- Conferência dos arquivos reais: cobertura dos 60 anos, contagens por ano/década, IDs/data sem duplicação, grau null, JSON idêntico ao incorporado no HTML e intervalo entre requisições.
- Renderização do template em ambiente DOM simulado: 569 fichas e seis décadas, sem erro. Também foi verificada a sintaxe JavaScript. Isso não é revisão visual em navegador.
- Uma chamada preliminar do teste de template sem o caminho do arquivo falhou por argumento ausente; a chamada com o JSON real foi executada e aprovada.

## Limites e proveniência

País é a área/país atual do artista no MusicBrainz, sem comprovação histórica independente. Eventos nacionais precisam estar explícitos; Worldwide não é expandido para países por suposição. Datas ausentes/parciais potencialmente anteriores bloqueiam inclusão. Capas são URLs CAA da edição escolhida, sem download de imagens ou cache local. Não foi feita auditoria independente nem atribuída confirmação A/B.

A busca elimina intervalos que cobrem o mês inteiro para remover datas só de ano/mês. Uma edição com eventos explícitos em todos os dias do mês pode ficar fora. Não há garantia de exaustividade. Os resultados dependem da classificação e cobertura do MusicBrainz.

Referência de campos e sintaxe: [MusicBrainz API Search](https://musicbrainz.org/doc/MusicBrainz_API/Search). O limite de 500 foi observado na resposta real do serviço. A rotina usa somente Python/curl existentes.

Publicação confirmada: commit `a9be1b7` enviado para `origin/main`, sem force. Scheduled criado e conferido como ACTIVE: `anivers-rios-de-lbuns-edi-o-di-ria-s-6h`, diariamente às 06h America/Sao_Paulo, ligado a esta conversa. A primeira chamada de criação falhou por ausência de destination/targetThreadId; a chamada corrigida com destination=thread criou a agenda, depois conferida pela ferramenta e pelo arquivo de configuração. Nenhuma rodada futura é tratada como já executada. Entrada no topo do HANDOFF registra a mudança de modo e esta entrega.
