# Projeto — Aniversários de álbuns
## Especificação v3 · 1º de dezembro de 2026

Esta versão substitui a v1 e a v2. Ela organiza o projeto em módulos, troca a pesquisa diária do zero por uma base de dados persistente, define regras objetivas de evidência, minutagem, design e conclusão, e estabelece como Claude e Codex trabalham juntos no mesmo repositório (Módulo 14). Todos os critérios centrais da v1 foram mantidos. Onde havia ambiguidade, foi aplicada uma **decisão padrão**, marcada com **[CONFIRMAR]** e listada no Módulo 11.

**Mudanças sobre a v2** (detalhes no Apêndice C): validação antecipada; precisão "semana" e definição de data para os anos 1960; regra de 29 de fevereiro; novas fontes primárias (hemerotecas, registros de copyright, discografias de selos); confiabilidade medida das fontes; monitoramento de mudanças nas bases; contexto editorial com fonte por afirmação; auditoria cruzada entre modelos; canal de correções do usuário; camada pessoal opcional; página de abertura e arquivo; colaboração Claude × Codex.

**Como ler.** Cada módulo trata de um assunto. Em caso de conflito entre módulos, vale a ordem de precedência do Módulo 0. Este documento é instrução de trabalho. O histórico das tentativas anteriores está resumido no Módulo 12 como contexto, não como instrução.

---

## Módulo 0 — Objetivo, princípios e precedência

### 0.1 Objetivo

Produzir diariamente, em português, um relatório discográfico ilustrado, abrangente e documental dos álbuns que fazem aniversário no dia e mês locais da edição (fuso America/Sao_Paulo). É um projeto de pesquisa musical, não de recomendação. O pesquisador não seleciona discos por gosto, fama, nota, popularidade, facilidade de pesquisa ou relevância comercial. Todos os discos elegíveis encontrados entram, inclusive obscuros, independentes e de circulação restrita.

### 0.2 Ordem de precedência (quando duas regras entrarem em conflito)

1. **Nunca fabricar.** Nenhum título, data, fonte, nota, duração, link ou confirmação inventados ou estimados.
2. **Critérios de elegibilidade e evidência** (Módulos 2 e 3).
3. **Cobertura exaustiva:** todo candidato do dia investigado e classificado.
4. **Metas numéricas** (Módulo 1). Elas orientam o esforço e nunca justificam relaxar os itens 1 a 3.
5. **Apresentação e estética** (Módulo 8). A estética nunca justifica remover conteúdo.

### 0.3 Princípios permanentes

- O usuário autorizou melhorias metodológicas e editoriais incrementais sem aprovação prévia, desde que sejam aditivas e não alterem os critérios centrais.
- Não remover conteúdo para melhorar a estética. Se a edição ficar grande, dividir em partes ou recolher detalhes, sem cortar fichas.
- Não incluir álbuns relacionados, discos semelhantes ou recomendações. Conexões históricas documentadas entre discos elegíveis do mesmo dia são permitidas.
- Não prometer trabalho em segundo plano sem mecanismo real. Não alegar horas de pesquisa, consultas ou cobertura que não ocorreram.
- Fontes listadas são fontes **disponíveis para consulta**, não fontes que se presume terem sido consultadas. A ficha só cita o que foi efetivamente consultado.

---

## Módulo 1 — Escopo e metas

### 1.1 Escopo cronológico definitivo

- **1960–2019**, sessenta anos, em seis décadas de prioridade equivalente.
- Fora do escopo: 1950–1959 e 2020 em diante. Nenhum recurso é deslocado para eles.

### 1.2 Data da edição

- A edição do dia D cobre os álbuns lançados no mesmo dia e mês de D, em qualquer ano de 1960 a 2019.
- Entrega desejada: **9h, horário de São Paulo**.
- O horário de início não é garantido por sessões agendadas. Com a base do Módulo 4, a edição diária leva minutos, e a pesquisa pesada acontece na construção e manutenção da base, não na manhã da edição.

### 1.2.1 Validação antecipada

- A base não muda de um dia para o outro, então a validação trabalha **à frente do calendário**: a rotina diária de validação processa os dias D+7 a D+30.
- A edição do dia D apenas monta o que já foi validado, mais as correções de última hora.
- Meta de longo prazo: um **almanaque completo dos 366 dias**, em que cada edição anual reaproveita e revalida o dia já construído.

### 1.3 Metas (reformuladas)

| Meta | Natureza | Como é usada |
|---|---|---|
| 10 discos por ano (600 por dia) | **Meta de investigação** | Cada um dos 60 anos é investigado até esgotar as fontes. Se o ano tiver menos de 10 discos com data comprovada, o relatório informa o número real e o **teto documental** do ano. |
| 100 confirmados (A/B) por dia | **Referência de publicação** | Objetivo de cobertura, sem teto: 150, 200 ou mais se comprovados. Não se encerra ao atingir 100. Se, esgotadas as fontes, houver menos de 100, a edição é publicada com o painel de cobertura, sem preencher a diferença. |
| Edição completa | **Critério de conclusão** (Módulo 10) | Todos os candidatos da base para o dia foram classificados em A, B, C ou D, e as fichas A/B têm todos os campos obrigatórios. |

### 1.4 Equidade entre décadas

- "Prioridade equivalente" significa **esforço equivalente**, não contagem igual.
- Datas digitais posteriores a 2015 são mais precisas, o que infla os anos 2010 de forma estrutural. O relatório mostra, por década, o número de candidatos, a proporção com data ao dia e a taxa de validação, para que a diferença fique visível e explicada.
- Décadas e anos com poucos resultados recebem buscas dirigidas adicionais (Módulo 5) antes de serem declarados com lacuna.

---

## Módulo 2 — Elegibilidade

### 2.1 Regra de data: lançamento original nacional

- A data principal é a do **primeiro lançamento comercial no país de origem do artista**: americano nos EUA, britânico no Reino Unido, alemão na Alemanha, brasileiro no Brasil, japonês no Japão, etc.
- **País de origem do artista:** país onde o artista ou grupo estava sediado na época do lançamento (área do artista no MusicBrainz como ponto de partida, corrigida pela biografia documentada).
- **Lançamento anterior em outro país:** é documentado na ficha. O disco também aparece em **Discos históricos** na data do lançamento anterior, sem entrar na contagem principal desse dia.
- **Primeiro formato:** vale o primeiro lançamento comercial no mercado nacional, em qualquer formato (LP, CD, cassete, digital). Lançamento digital seguido de físico usa a data digital.
- **Ambiguidade não resolvida** (artista multinacional, selo estrangeiro, coprodução): documentar o problema e classificar como C até que uma fonte resolva. Nunca escolher uma data por conveniência.

### 2.2 Casos de referência para a regra de data

As datas abaixo **não estão validadas**: são casos de teste, a verificar.

| Caso | Problema | Tratamento |
|---|---|---|
| Led Zeppelin, *Led Zeppelin II* | Banda britânica. A Wikipedia indica lançamento nos EUA (22/10/1969) antes do Reino Unido (31/10/1969), sem fonte citada para a data britânica. | Data principal: Reino Unido. Fica em C até haver fonte primária britânica (Music Week, Record Mirror, anúncio do selo). A data americana entra em Discos históricos. |
| The Jimi Hendrix Experience, *Are You Experienced* | Artista americano, grupo formado e sediado em Londres, primeiro lançamento no Reino Unido. | Pela definição de 2.1 (sede do grupo), país de origem = Reino Unido. **[CONFIRMAR]** |
| Aphex Twin, *Selected Ambient Works 85–92* | Artista britânico, selo belga (Apollo, subselo da R&S). Datas divergentes nas bases. | Documentar o país da primeira edição e a divergência. Não omitir nem rebaixar o disco por conveniência. |
| Stan Getz e João Gilberto, *Getz/Gilberto* | Coautoria Brasil–EUA, gravado em Nova York, selo americano. | Álbum colaborativo: país do lançamento original (EUA), anotando a coautoria brasileira. **[CONFIRMAR]** |
| Megadeth, *Youthanasia* · Rage Against the Machine, *The Battle of Los Angeles* | Mencionados em correções anteriores. | Revalidar do zero. A v1 não registra o motivo da correção. |

### 2.3 Tipos de lançamento

| Tipo | Decisão | Marcação |
|---|---|---|
| Álbum de estúdio original | Inclui | — |
| Álbum ao vivo lançado como obra contemporânea do artista | Inclui | AO VIVO |
| Ao vivo de arquivo (lançamento póstumo ou de série de arquivo, gravação de outra época) | Exclui da contagem principal **[CONFIRMAR]** | — |
| Coletânea, best-of, greatest hits, antologia | Exclui | — |
| EP, single, demo | Exclui | — |
| Reedição, remaster, edição comemorativa, sessões inéditas de arquivo | Exclui como aniversário original | — |
| Álbum colaborativo (dois ou mais artistas creditados) | Inclui | COLABORAÇÃO |
| Split (dois artistas, lados separados) | Inclui **[CONFIRMAR]** | SPLIT |
| Trilha sonora original (repertório inédito composto para a obra) | Inclui **[CONFIRMAR]** | TRILHA |
| Trilha de canções pré-existentes de vários artistas | Exclui (equivale a coletânea) | — |
| Gravação original de elenco (musical) | Inclui **[CONFIRMAR]** | ELENCO |
| Mixtape com repertório original, lançada como obra de duração de álbum | Inclui **[CONFIRMAR]** | MIXTAPE |
| DJ mix | Exclui | — |
| Nova gravação de repertório clássico lançada como álbum | Inclui; o aniversário é da gravação lançada | CLÁSSICO |
| Álbum natalino ou temático | Inclui se cumprir todos os critérios, como qualquer outro. Nunca relaxar critérios para incluí-lo. **[CONFIRMAR]** | TEMÁTICO |
| Álbum duplo ou triplo de material inédito | Inclui, uma entrada | — |

**EP ou álbum?** Vale a designação original do artista ou do selo. Sem designação, usar o tipo principal do MusicBrainz. Persistindo a dúvida, documentar e classificar como C.

### 2.4 Tipos de data: não confundir

Distinguir sempre: data de gravação, data de apresentação ao vivo, publicação digital tardia, upload ao Bandcamp, pré-venda, importação, primeira prensagem, data de copyright (℗/©) e lançamento comercial original. Só o lançamento comercial original nacional vale como data principal.

### 2.5 Precisão da data

Toda data registrada tem um campo de precisão: **dia**, **semana**, **mês** ou **ano**.

- Só datas com precisão **dia** entram na contagem principal.
- Datas com precisão semana, mês ou ano nunca são "completadas" com dia 1 ou com qualquer outro dia.
- Discos com precisão **semana** cuja semana documentada contém o dia da edição aparecem na seção **"Lançados nesta semana (data semanal)"**, fora da contagem principal. **[CONFIRMAR]**

### 2.5.1 O que é "data de lançamento" antes dos dias fixos de lançamento

Nos anos 1960 e 1970, muitos discos não tinham uma data única. Hierarquia para decidir a data ao dia:

1. Data de lançamento anunciada pelo selo ou pelo artista na época (comunicado, anúncio, catálogo).
2. Data de expedição ou de chegada às lojas documentada em fonte contemporânea.
3. Data citada em fonte secundária curada que identifica sua origem primária.

A semana de uma lista de novos lançamentos (ex.: "New Album Releases" da Billboard) ou de uma crítica fornece precisão **semana**, nunca dia. Data de crítica, de entrada em parada ou de copyright **não** é data de lançamento, mas pode servir de limite ("lançado até tal data") para detectar erros.

### 2.6 Datas de placeholder (regra reforçada)

Bases de streaming, calendários e alguns agregadores gravam datas incompletas como **dia 1** (1º do mês) ou **1º de janeiro**. Para qualquer data em dia 1:

- é necessária ao menos uma fonte que **afirme explicitamente o dia**: texto, anúncio, catálogo do selo ou lista de lançamentos. Um campo de data de streaming ou de calendário não basta;
- toda edição de dia 1 (1º de qualquer mês) passa por auditoria reforçada de placeholders, com número de rejeições informado no relatório.

### 2.6.1 29 de fevereiro

Discos lançados em 29/02 de anos bissextos (1960, 1964, … 2016):

- em anos bissextos, entram normalmente na edição de 29/02;
- em anos comuns, aparecem na edição de **28/02**, em subseção própria ("Nascidos em 29 de fevereiro"), sem entrar na contagem principal do dia 28. **[CONFIRMAR]**
- a idade é calculada em anos completos a partir da data real.

### 2.7 Sinais de alerta de data

Usar como **alerta, nunca como prova**: dias de lançamento padronizados por mercado e época, por exemplo sexta-feira global desde julho de 2015, terça-feira nos EUA a partir do fim dos anos 1980 e segunda-feira no Reino Unido em boa parte das décadas de 1980 a 2010 (verificar cada padrão antes de aplicar). Uma data fora do padrão exige uma segunda checagem, não exclusão automática.

---

## Módulo 3 — Evidência e genealogia das fontes

### 3.1 Classes de fonte

| Classe | Definição | Exemplos |
|---|---|---|
| **P — primária** | Origem direta do lançamento ou registro contemporâneo | Selo, artista ou distribuidora oficiais; encarte e rótulo; anúncio ou lista de lançamentos em imprensa da época (Billboard, Cash Box, Record World, Music Week, Record Mirror, RPM, jornais locais); catálogo oficial de época; Oricon; loja nacional que vendeu o produto no lançamento, com data de lançamento do produto (ex.: CDJapan e Tower Records Japan para lançamentos japoneses da era do CD) |
| **S — secundária curada** | Base com edição comunitária ou especializada e histórico próprio | MusicBrainz, Discogs, Jazzdisco, Encyclopaedia Metallum, Prog Archives, Babyblaue Seiten, IMMuB, Discografia Brasileira, Dicionário Cravo Albin, Discos do Brasil, VGMdb, 45worlds |
| **T — terciária ou derivada** | Agrega ou copia de outras fontes | Wikipedia, Wikidata, AOTY, RYM, AllMusic, calendários (Albums Birthdays, Plastic, musicOnOff, Music Anniversaries, The Early Stuff, Vinyl Tools, CrateDrop), metadados de streaming, sites de crítica |

**Rastreamento:** se uma fonte T cita uma fonte P (ex.: Wikipedia citando um anúncio da Billboard), a evidência é a fonte P, que deve ser consultada diretamente sempre que possível. Se não puder ser consultada, registrar "P citada por T, não verificada" e tratar como S.

### 3.2 Genealogia

Duas fontes só são **independentes** se não derivam uma da outra nem de uma origem comum. Exemplos de genealogia comum:

- calendário que copia a Wikipedia, que copia o Discogs;
- entrada do Discogs que cita o MusicBrainz, ou o inverso;
- várias lojas usando o mesmo feed de metadados da distribuidora.

Cada fonte registrada leva o campo `genealogia` (de onde ela declara ou aparenta ter tirado a data).

### 3.3 Graus de evidência

| Grau | Condição | Conta como confirmado? |
|---|---|---|
| **A** | Ao menos uma fonte P confirma a data, com precisão dia, no país correto | Sim |
| **B** | Duas ou mais fontes S (ou S + P citada não verificada) de **genealogias distintas** concordam na data ao dia e no país, sem contradição de fonte P | Sim |
| **C** | Pendente: fonte única, genealogia comum, precisão insuficiente, conflito não resolvido, placeholder suspeito | Não |
| **D** | Data incorreta, lançamento inelegível ou excluído | Não |

### 3.4 Resolução de conflitos

1. A fonte P prevalece sobre S e T.
2. Entre fontes P, prevalece a mais próxima do lançamento (anúncio da semana de lançamento antes de catálogo retrospectivo).
3. Entre fontes S, prevalece a que cita fonte, depois a que tem histórico de edição mais recente e fundamentado.
4. Sem resolução: classificar como C e documentar as duas datas com as fontes.

### 3.5 Regras de honestidade

- Pendências (C) aparecem em seção própria e nunca substituem o relatório.
- Não alegar cobertura integral sem investigação efetiva.
- Lacuna real após esgotar alternativas é documentada com as fontes tentadas.

### 3.6 Confiabilidade medida das fontes

- Cada vez que uma fonte de classe superior desmente outra, o caso é registrado na tabela `discordancias_fonte` (fonte desmentida, fonte que desmentiu, tipo de erro: dia, mês, ano, país, placeholder).
- Mensalmente, o pipeline calcula a taxa de erro por fonte e por década.
- Fontes com taxa de erro alta numa década perdem peso nela (ex.: deixam de contar para B naquela década). Mudanças de peso são propostas ao usuário, não aplicadas sozinhas (Módulo 14).

### 3.7 Monitoramento de mudanças nas bases

- A cada atualização dos dumps, o pipeline compara as datas, países e tipos de todos os discos já publicados.
- Qualquer mudança gera um item de revisão na fila (`tipo: mudanca_base`). Se a revisão confirmar o erro anterior, entra uma correção (Módulo 9).

---

## Módulo 4 — Arquitetura e pipeline

### 4.1 Por que mudar

As tentativas anteriores pesquisavam tudo do zero, numa sessão, pela web. Isso não é viável:

- Cada ficha completa exige de 10 a 15 consultas. Cem fichas somam de 1.000 a 1.500 consultas por dia, sem contar a descoberta.
- Num teste feito em 1º/12/2026 pelo ambiente de pesquisa do Claude: a API e a busca do MusicBrainz foram bloqueadas (o site proíbe leitura automatizada); as páginas de Discogs, Rate Your Music, AOTY e CDJapan recusaram a leitura; a API da Apple foi bloqueada pela rede do ambiente. Só a Wikipedia foi lida. Outros ambientes, como o do Codex ou o computador do usuário, podem ter outro acesso, e isso precisa ser testado antes de cada fase.

Resultado: o pesquisador ficava preso a trechos de busca e à Wikipedia, encerrava nos candidatos, repetia discos e concentrava resultados nos anos 2010.

### 4.2 Nova arquitetura: base persistente + edição diária

**Fase 0 — Base local (uma vez, depois atualização periódica). Responsável sugerido: Codex.**

- Repositório Git com scripts, base **SQLite** (ou PostgreSQL) e exportações CSV.
- Fontes da base:
  - **MusicBrainz:** dump completo (dados centrais em CC0, snapshot duas vezes por semana), importado com `mbdata` ou equivalente. Usar o dump, não a API, que tem limite aproximado de 1 requisição por segundo (conferir a documentação).
  - **Discogs:** dumps mensais em XML (lançamentos, masters, artistas, selos), importados com `discogs-xml2db` ou equivalente.
- Tabelas próprias do projeto: candidatos, fontes, evidências, durações, links, capas, notas, correções (Apêndice B).
- Ligação entre as bases: link de URL do Discogs dentro do MusicBrainz, código de barras, catálogo + selo e, por último, título + artista + ano, sempre revisando correspondências incertas.
- Primeira medição obrigatória: **quantos álbuns elegíveis com precisão dia existem para cada dia do ano e cada ano de 1960 a 2019**, nas duas bases. Isso estabelece o teto documental realista e alimenta o painel de cobertura.

**Fase 1 — Extração diária (automática).** Consulta da fatia do dia (Apêndice A); aplicação dos filtros de tipo do Módulo 2; cruzamento MusicBrainz × Discogs; classificação provisória (B automático quando as duas bases concordam ao dia, no país, com genealogias distintas); fila de conflitos.

**Fase 2 — Validação (agente).** Prioridades da fila: (1) conflitos de data; (2) datas em dia 1 e 1º de janeiro; (3) casos de país ambíguo; (4) candidatos C com fonte única; (5) promoção de B para A com fonte primária quando acessível. Cada consulta é registrada com URL, classe, genealogia e data de acesso.

**Fase 3 — Enriquecimento.** Duração (Módulo 6), capa, links, notas (Módulo 7). Automático sempre que houver API ou dado na base; manual e marcado como tal quando não houver.

**Fase 4 — Texto editorial.** Escrito apenas para fichas A/B, a partir de fatos registrados na base, com fontes.

**Fase 5 — Renderização.** A base exporta um JSON do dia, e o template fixo do Módulo 8 gera a página. O CSV sai do mesmo JSON.

**Fase 6 — Auditoria pré-publicação** (Módulo 10).

**Calendário das fases.** As fases 1 a 4 rodam para os dias D+7 a D+30 (validação antecipada, Módulo 1.2.1). Na manhã do dia D, rodam apenas a revisão final da fila do dia, a Fase 5 e a Fase 6.

**Log de execução.** Cada rodada de qualquer fase grava em `auditoria/logs/` um registro com: fase, agente, início e fim, dias processados, itens processados, fontes consultadas, fontes que falharam (com o erro) e itens deixados pendentes, com o motivo.

**Contribuição às bases.** Quando a Fase 2 encontrar fonte primária que corrige uma data do MusicBrainz, a correção pode ser submetida ao MusicBrainz citando a fonte (por um editor humano ou com autorização explícita do usuário). O identificador da edição submetida é registrado na ficha.

### 4.3 Modo de transição (enquanto a base não existe)

Enquanto a Fase 0 não estiver concluída:

- a edição é declarada **parcial** no topo, com o motivo;
- só entram fichas A/B efetivamente validadas;
- campos que não puderam ser consultados aparecem como "não consultado", nunca estimados;
- o painel de cobertura mostra, por ano, quantos candidatos foram encontrados e quantos validados;
- as fontes bloqueadas ou inacessíveis na sessão são listadas.

### 4.4 Persistência

- Estado atual: **nenhum catálogo persistente configurado**. Não alegar que existe banco de dados até que exista.
- Local recomendado: repositório Git (no computador do usuário ou do Codex), com a base e um CSV acumulado versionado.
- Edições agendadas só leem e escrevem nesse local se ele estiver efetivamente conectado à sessão.

---

## Módulo 5 — Descoberta e abrangência

### 5.1 Ordem de descoberta

1. **Por data, nas bases** (Fase 1). É o único método exaustivo.
2. **Buscas dirigidas para pontos fracos das bases**, por país, idioma, cena e selo:
   - Brasil: IMMuB, Discografia Brasileira, Dicionário Cravo Albin, Discos do Brasil, catálogos de gravadoras e distribuidoras nacionais, lojas especializadas.
   - Japão: Oricon, Billboard Japan, CDJapan/Neowing, Tower Records Japan, HMV Japan, Disk Union, Rakuten, OTOTOY, VGMdb.
   - Alemanha e Europa continental: Babyblaue Seiten, jpc, Record Shop X, FNAC.
   - Imprensa da época digitalizada no World Radio History: Billboard, Cash Box, Record World, Music Week, Record Mirror, RPM. É a melhor fonte primária acessível para datas dos anos 1960 a 1980.
3. **Discografias de artistas, músicos e produtores**, e catálogos de selos por número de catálogo (selo → catálogo → data).
4. **Auditoria reversa** de títulos canônicos e obscuros conhecidos para o dia, verificando se a base os capturou.

### 5.2 Matriz de gêneros como auditoria

A matriz é usada para **detectar lacunas**, não como roteiro de centenas de buscas na web:

1. Cada candidato recebe gêneros a partir de tags do MusicBrainz, estilos do Discogs e, quando consultado, RYM.
2. Os gêneros são mapeados na hierarquia da matriz (RYM como referência, com MusicBrainz Genres, Discogs Styles e Every Genre como complemento). Distinguir descendência taxonômica de mera associação e deduplicar sobreposições.
3. Para cada década, ramos da matriz com zero candidatos ou subrepresentação evidente recebem busca dirigida (cena, selo, loja especializada, fontes em idioma local).
4. O relatório lista os ramos auditados e os que continuaram vazios após busca real.
5. Não excluir gêneros de fora da lista, nem impor quotas por gênero.

**Matriz integral fornecida pelo usuário (RYM)**, a ser investigada recursivamente com descendentes, microgêneros, grafias locais, sinônimos históricos, fusões, cenas, movimentos e tradições:

Abstract Hip Hop; Afrofuturism; Alt-Country; Alternative Dance; Alternative Metal; Alternative R&B; Alternative Rock; Alt-Pop; Ambient; Ambient Pop; Ambient Techno; Americana; American Folk Music; AOR; Art Pop; Art Punk; Art Rock; Atmospheric Black Metal; Atmospheric Sludge Metal; Avant-Folk; Avant-Garde Jazz; Avant-Garde Metal; Avant-Prog; Baroque Pop; Big Band; Blackgaze; Black Metal; Blues; Blues Rock; Boom Bap; Bossa nova; Brazilian Music; Britpop; BRock; Brutal Death Metal; Chamber Folk; Chamber Pop; Chillout; Classical Music; Conscious Hip Hop; Contemporary Folk; Contemporary R&B; Cool Jazz; Country; Country Rock; Dance; Dance-Pop; Dark Ambient; Darkwave; Death Doom Metal; Death Metal; Dissonant Black Metal; Dissonant Death Metal; Doom Metal; Downtempo; Dream Pop; Drone; Drone Metal; East Coast Hip Hop; ECM-Style Jazz; Electric Blues; Electronic; Electronic Dance Music; Electropop; Emo; Emo-Pop; European Music; Experimental; Experimental Hip Hop; Experimental Rock; Folk; Folk Metal; Folk Rock; Free Jazz; Funk; Gangsta Rap; Garage Psych; Garage Punk; Garage Rock; Garage Rock Revival; Glam Metal; Glam Rock; Glitch; Gothic Metal; Gothic Rock; Grindcore; Grunge; Hard Bop; Hardcore Hip Hop; Hardcore [Punk]; Hardcore Punk; Hard Rock; Heartland Rock; Heavy Metal; Heavy Psych; Hip Hop; Hispanic American Music; Hispanic Music; House; IDM; Indie Folk; Indie Pop; Indie Rock; Indietronica; Industrial Metal; Industrial / Noise; Industrial Rock; Jam Band; Jangle Pop; Jazz; Jazz-Funk; Jazz Fusion; Jazz Rap; Jazz-Rock; Krautrock; Laurel Canyon Scene; Los Angeles Counterculture; Math Rock; Melodic Black Metal; Melodic Death Metal; Metal; Metalcore; Midwest Emo; Midwest Hip Hop; Minimal Techno; Modern Classical; MPB; Neo-Psychedelia; Neo-Soul; The New Thing; New Wave; Noise; Noise Pop; Noise Rock; Northern American Music; NWOBHM; Pop; Pop Punk; Pop Rap; Pop Rock; Pop Soul; Post-Bop; Post-Hardcore; Post-Industrial; Post-Metal; Post-Punk; Post-Punk Revival; Post-Rock; Power Metal; Power Pop; Progressive Electronic; Progressive Folk; Progressive Metal; Progressive Pop; Progressive Rock; Progressive Soul; Psychedelia; Psychedelic Folk; Psychedelic Pop; Psychedelic Rock; Punk / Post-Punk / Hardcore; Punk Rock; R&B / Soul / Funk; Regional Music; Rock; Rock Opera; Roots Rock; Samba; Scene; Scenes & Movements; Screamo; Shoegaze; Singer-Songwriter; Skate Punk; Slacker Rock; Slowcore; Sludge Metal; Soft Rock; Sophisti-Pop; Soul; South American Music; Southern Hip Hop; Southern Rock; Space Rock; Space Rock Revival; Spiritual Jazz; Stoner Metal; Stoner Rock; Symphonic Metal; Symphonic Prog; Synthpop; Technical Death Metal; Techno; Thrash Metal; Traditional Folk Music; Trap; Vocal Jazz; West Coast Hip Hop; Western Classical Music.

Investigar também cenas regionais e repertórios em idiomas locais. Nos anos 1960, aprofundar jazz, soul, Motown/Tamla, Verve, Atlantic, Columbia, RCA, rock, folk e LPs nacionais.

### 5.3 Fontes cumulativas, com função de cada uma

A lista é cumulativa e aberta. Função: **D** = descoberta, **V** = validação de data, **M** = minutagem e tracklist, **E** = metadados de edição (selo, catálogo, código de barras), **N** = notas e recepção, **L** = links e disponibilidade. A classe (P/S/T) segue o Módulo 3.

**Bases e discografias**

| Fonte | Classe | Função | Observação |
|---|---|---|---|
| MusicBrainz | S | D V M E | Via dump. Leitura automatizada do site bloqueada no teste de 01/12/2026. |
| Discogs | S | D V M E | Via dump mensal. Páginas bloqueadas no teste. |
| Discogs Marketplace | — | E | Mesmo banco do Discogs: **não é fonte independente** de data. |
| Wikipedia / Wikidata | T | D | Rastrear para a fonte citada. |
| AllMusic | T | D N | |
| Rate Your Music | T | D N | Sem API pública; leitura automatizada bloqueada no teste. Consulta manual. |
| Album of the Year (AOTY) | T | D N | Leitura automatizada bloqueada no teste. Consulta manual. |
| Bandcamp | P (para lançamentos do próprio artista ou selo) / T | D V M L | Distinguir data de upload da data de lançamento original. |
| Albums Birthdays, Plastic, musicOnOff, Vinyl Tools, CrateDrop, Music Anniversaries, The Early Stuff | T | D | Só descoberta; verificar genealogia. |
| 45worlds | S | D V E | |
| Encyclopaedia Metallum, Metal Storm, Metal Music Archives | S / T | D V | |
| Prog Archives, Babyblaue Seiten | S | D V | |
| Jazz Music Archives, Jazzdisco | S | D V E | Jazzdisco é forte em sessões e números de catálogo. |
| VGMdb | S | D V E M | |
| Sputnikmusic | T | D N | |
| IMMuB, Discografia Brasileira, Dicionário Cravo Albin, Discos do Brasil | S | D V E | Prioritários para o Brasil. |

**Paradas e imprensa**

| Fonte | Classe | Função |
|---|---|---|
| Official Charts, Billboard, Oricon, Billboard Japan | P / S | V |
| World Radio History (Billboard, Cash Box, Record World, Record Mirror, Music Week, RPM) | P | V |
| Jornais e periódicos locais | P | V |
| NME, MOJO, Uncut, Louder Than War, Paste, Resident Advisor, The Quietus, Pitchfork, Trouser Press, RapReviews, HipHopDX, UndergroundHipHop, Maximum Rocknroll | T (P quando a matéria é contemporânea e anuncia o lançamento) | D V N |

**Catálogos oficiais de selos e distribuidoras (P)**

Blue Note, ECM, Mosaic Records, Dischord, Revelation, Important Records, PAN, Touch, Editions Mego, Naxos, Deutsche Grammophon e qualquer outro selo ou distribuidora com catálogo oficial.

**Lojas de discos (uso obrigatório para descoberta e validação)**

| Região | Lojas | Uso |
|---|---|---|
| Japão | CDJapan/Neowing, Tower Records Japan, HMV Japan, Disk Union, Rakuten, OTOTOY | Data de lançamento do produto (P para lançamentos japoneses da era do CD e do digital); catálogo; código de barras. CDJapan bloqueou leitura automatizada no teste. |
| EUA | Amoeba, Dusty Groove, Forced Exposure | D E |
| Reino Unido | Rough Trade, Juno Records, Bleep, Boomkat, eil.com, HMV | D E; Juno e Bleep fortes em eletrônica |
| Europa | FNAC, jpc, Record Shop X, Presto Music | D E; Presto forte em clássico |
| Internacional | MusicStack, Discogs Marketplace, Beatport | D E; Beatport tem data confiável para lançamentos digitais de eletrônica |
| Brasil | Lojas especializadas, catálogos de gravadoras e distribuidoras | D V E |

Pesquisar produtos esgotados e arquivos históricos, por data, formato, gênero, número de catálogo e código de barras. Distinguir importações e reedições.

**Fontes primárias adicionadas na v3**

| Fonte | Classe | Função | Observação |
|---|---|---|---|
| Hemeroteca Digital da Biblioteca Nacional (Brasil) | P | V | Jornais brasileiros digitalizados (ex.: Jornal do Brasil, Correio da Manhã). Prioritária para LPs brasileiros dos anos 1960 a 1980. |
| Google Books (anos digitalizados da Billboard e de outras revistas) | P | V | Pesquisa de texto completo; complementa o World Radio History. |
| Trove (Austrália), Delpher (Holanda), Gallica (França) e arquivos de jornais equivalentes | P | V | Imprensa nacional digitalizada. |
| Registros de copyright dos EUA (Catalog of Copyright Entries e catálogo público do Copyright Office) | P | V | Gravações sonoras a partir dos anos 1970; a data de publicação registrada serve como limite e, quando explícita, como evidência. |
| Discografias de selos feitas por pesquisadores (ex.: Both Sides Now Publications) | S | D V E | Fortes em selos americanos dos anos 1950 a 1970. |

**Fontes técnicas adicionadas na v2**

| Fonte | Função | Observação |
|---|---|---|
| Cover Art Archive | Capas | Ligado ao identificador do MusicBrainz. |
| API de busca da Apple (iTunes Search, país BR) | L | Links do Apple Music Brasil. Bloqueada no ambiente de pesquisa do Claude no teste; testar em outro ambiente. |
| Odesli (song.link) | L | Resolve links entre plataformas (Apple Music, Tidal, Deezer, Spotify e outras), com país configurável. Acesso sem chave retirado em 2026; pedir chave a developers@song.link. Não cobre Qobuz. |
| Last.fm API, ListenBrainz | N (popularidade) | Alternativa acessível às contagens de avaliações; sempre identificar a plataforma. |

---

## Módulo 6 — Minutagem (regra absoluta)

- Pesquisar a duração de **todos** os discos apresentados, inclusive ao vivo, históricos e pendências documentadas. Não abandonar por obscuridade ou dificuldade.
- **Edição de referência:** a primeira edição nacional, sem faixas bônus posteriores.
- **Ordem de fontes:**
  1. Tempos medidos da edição original em CD (MusicBrainz com TOC do disco, ou soma das faixas da edição original).
  2. Tempos impressos no rótulo, no encarte ou na contracapa da edição original (Discogs, imagens, catálogos).
  3. Página do artista ou selo (Bandcamp, catálogo oficial).
  4. Lojas e streaming, **somente** se a tracklist for idêntica à original (conferir número e ordem de faixas).
- **Soma:** somar todas as faixas e todos os discos. Registrar a soma e a origem (`duracao_fonte`).
- **Divergências:** tempos de rótulo de LP podem diferir dos reais. Diferenças de até 10 segundos são registradas sem alarde. Diferenças maiores, ou versões com faixas diferentes, são explicadas na ficha.
- **Formato:** mm:ss ou h:mm:ss.
- **Ausência:** só registrar "duração não documentada" depois de consultar, no mínimo, MusicBrainz, Discogs, Bandcamp ou página oficial, uma loja e uma plataforma de streaming, listando as fontes tentadas. Nunca estimar.

---

## Módulo 7 — Ficha editorial

### 7.1 Campos

**Identificação**
- Artista, título original (e tradução ou transliteração quando útil), tipo e marcações (AO VIVO, COLABORAÇÃO, SPLIT, TRILHA, ELENCO, MIXTAPE, CLÁSSICO, TEMÁTICO).
- Data completa, precisão, ano, idade (aniversário em anos), país do lançamento, país do artista.
- Grau de evidência (A/B) e fontes da data, com classe e genealogia.

**Disco**
- Duração integral em destaque, com a fonte. Número de faixas. Número de discos.
- Gravadora original, produtor, posição na discografia (ex.: 3º álbum de estúdio).
- Primeira edição: formato, selo, número de catálogo, código de barras quando documentado.
- Diferenças entre metadados da edição original e do streaming (data, tracklist, duração).

**Gênero**
- Gênero e subgêneros, com origem da classificação (RYM, MusicBrainz, Discogs).

**Recepção**
- Notas RYM e AOTY (crítica e público separados), número de avaliações, escala e data de consulta, **somente se efetivamente consultadas**. Caso contrário: "não consultado".
- Popularidade alternativa (Last.fm, ListenBrainz), quando usada, sempre com a plataforma identificada e nunca misturada com notas.

**Contexto**
- Contexto histórico, cena local, conexões documentadas entre músicos e produtores, faixas essenciais.
- Estreia, última obra em vida, mudança de formação, prêmios e presença em listas históricas, quando documentados.
- **Fonte por afirmação:** toda afirmação factual do contexto (quem tocou, onde foi gravado, o que o disco representou, prêmios) tem uma fonte registrada na tabela `afirmacoes`. Afirmação sem fonte não entra. Juízos de valor são atribuídos a quem os fez ("segundo a crítica da Rolling Stone de 1971…"), nunca apresentados como fato.

**Idioma e escrita**
- Título e artista na escrita original (ex.: kanji, cirílico, hangul), com romanização e, quando útil, tradução.

**Acesso**
- Capa real individual da primeira edição (ou marcada "capa de outra edição" quando for o caso).
- Links diretos verificados: Apple Music Brasil, Qobuz Brasil, Tidal Brasil, Bandcamp. Cada link leva a data de verificação. Sem verificação, não há link. Nunca inventar URL nem afirmar disponibilidade regional sem conferir.

### 7.2 Proibição expressa

Nenhum álbum relacionado, disco semelhante ou recomendação de outros álbuns. Nenhuma seção de recomendações fora do aniversário.

---

## Módulo 8 — Apresentação e design

### 8.1 Arquitetura

- **Template fixo + dados.** Um único template HTML lê o JSON do dia, gerado pela base. O design não muda de edição para edição, nada é removido por estética, e o CSV sai do mesmo dado.
- Uma página por edição. Se ficar pesada, dividir por década em páginas ligadas, sem reduzir conteúdo.

### 8.1.1 Camadas de leitura (aditivas, nada é removido)

- **Abertura de uma tela:** status, régua de cobertura, números principais, cinco destaques e aniversários redondos, com acesso direto à edição completa.
- **Edição completa:** todas as seções de 8.2.
- **Arquivo:** página de calendário com todas as edições publicadas e busca por artista, título, ano, país, gênero e selo.

### 8.1.2 Canal de correções do usuário

Cada ficha tem uma ação "apontar problema" (data errada, país errado, duração errada, disco faltando, outro), com campo de texto. Os apontamentos vão para a fila de validação (`tipo: apontamento_usuario`), com prioridade alta. Se o template não puder gravar dados, o apontamento é gerado como texto pronto para colar no `HANDOFF.md`.

### 8.1.3 Imagens

- Capas guardadas em cache no repositório (miniaturas), com a URL de origem registrada. Links externos quebram com o tempo.
- Enquanto a página for privada, usar capas e notas de terceiros não é problema. Antes de qualquer publicação aberta, revisar o uso de capas, notas do RYM e do AOTY e textos de terceiros.

### 8.2 Ordem das seções

1. **Cabeçalho:** nome do projeto, data da edição por extenso, status (COMPLETA ou PARCIAL, com motivo).
2. **Régua de cobertura:** 60 células (1960–2019), uma por ano, em tons de uma só cor conforme o número de confirmados. Ao passar o cursor: candidatos, confirmados A/B, pendentes C e teto documental do ano.
3. **Sumário e estatísticas reais:** total de confirmados, por década, por grau de evidência, por país, por tipo; candidatos analisados; rejeições por placeholder.
4. **Seis seções de década** (1960–2019), sempre presentes, inclusive sem resultados comprovados, caso em que mostram o que foi investigado. Dentro de cada década, ordem por ano e depois por artista.
5. **Discos históricos** (datas regionais anteriores), separados da contagem.
5a. **Lançados nesta semana (data semanal)** e, em 28/02 de anos comuns, **Nascidos em 29 de fevereiro**, ambos fora da contagem.
6. **Painéis:** duração acumulada dos confirmados; álbuns de até 35 minutos; acima de 60 minutos.
7. **Joias escondidas, clássicos e aniversários redondos** (critérios em 8.5).
8. **Rankings** (critérios em 8.5).
9. **Cinco destaques editoriais**, exatamente cinco, em texto, sem repetir capas.
10. **Pendências (C)** com motivo e próxima fonte a consultar.
11. **Lacunas:** anos, décadas e ramos de gênero sem resultado após busca real, com as fontes tentadas.
12. **Correções** de relatórios anteriores, com data e motivo.
13. **Metodologia e fontes efetivamente consultadas**, incluindo as inacessíveis na sessão.
14. **Download do CSV do dia.**

### 8.3 Ficha visual

- Grade de duas colunas no desktop e uma no celular.
- Capa individual de cerca de 160 px, proporção quadrada fixa, carregamento sob demanda e texto alternativo ("Capa de [título], [artista], [ano]"). Nenhum mosaico, capa coletiva ou repetição decorativa.
- Título em serifada; artista logo abaixo; metadados de edição (selo, catálogo, formato, código de barras) em fonte monoespaçada, agrupados.
- Selo de evidência (A ou B) e etiquetas de tipo (AO VIVO etc.) discretos, só texto, sem emojis.
- **Barra de duração proporcional** em escala fixa de 0 a 80 minutos (discos maiores ultrapassam a escala com indicação), com o valor numérico ao lado.
- Destaque discreto para aniversários redondos (ex.: "50 anos").
- Blocos recolhíveis para fontes, conflitos, diferenças de streaming e notas de edição: a ficha fica compacta sem perder conteúdo.

### 8.4 Sistema visual

- **Tom:** revista discográfica, refinada, densa, compacta e legível, com hierarquia tipográfica clara. Sem emojis.
- **Tipografia:** serifada de exibição para títulos (ex.: Fraunces ou Source Serif); sem serifa para texto (ex.: Inter); monoespaçada para metadados e durações (ex.: IBM Plex Mono). Corpo de 15 a 16 px na tela.
- **Cor:** fundo papel claro, texto quase preto, uma cor de destaque. Cada década pode ter um tom discreto no cabeçalho da seção, nunca nas fichas.
- **Navegação:** índice lateral fixo por década e filtros por país, gênero, evidência, tipo e faixa de duração.
- **Modo escuro** e **folha de impressão** (impressão com todos os blocos expandidos).

### 8.5 Critérios objetivos das seções especiais

| Seção | Critério |
|---|---|
| Joias escondidas | Confirmados com nota consultada e número de avaliações no quartil inferior dos confirmados do dia, na mesma plataforma. Mostrar o número de avaliações. |
| Clássicos | Presença documentada em listas históricas, prêmios ou certificações, com fonte. Não usar nota nem fama percebida. |
| Aniversários redondos | 10, 20, 25, 30, 40, 50 e 60 anos (e outros múltiplos de 5 a partir de 25, se desejado **[CONFIRMAR]**). |
| Top 10 RYM, Top 10 AOTY público, Top 5 AOTY crítica, Top 10 por número de avaliações | Apenas entre confirmados, apenas com notas efetivamente consultadas, com plataforma, escala e data. Sem notas suficientes: seção mostrada como "indisponível nesta edição", com o motivo. |
| Divergência crítica × público | Só em escalas convertidas para 0–100 e explicadas. |

Rankings não contam como destaques.

---

## Módulo 9 — Dados e auditoria longitudinal

### 9.1 Registros

- Tabela normalizada exportável em CSV (Apêndice B), com identificadores do MusicBrainz e do Discogs quando disponíveis.
- Deduplicação por identificador. Sem identificador, por artista + título + data + país, com revisão manual.
- Toda alteração de um registro já publicado gera uma entrada de correção (data, campo, valor antigo, valor novo, motivo, fonte).

### 9.2 Catálogo acumulativo

Só existe se houver armazenamento persistente efetivamente configurado e autorizado (Módulo 4.4). Estado atual: **não configurado**.

### 9.3 Auditoria periódica

Na primeira edição de cada semana (segunda-feira) e de cada mês: auditoria comparativa com os dados anteriores **realmente acessíveis**, incluindo confirmações por década, taxa de validação, erros e correções, fontes, países, gêneros e lacunas. Sem dados anteriores acessíveis, dizer isso, sem inventar histórico.

### 9.4 Integração pessoal

O usuário mantém Apple Music, Qobuz e Tidal no Brasil e usa Last.fm, RYM e AOTY. Cruzar biblioteca e histórico pessoal **somente** com acesso real e autorização; não inferir audições. Estado atual: **não configurado**.

Camadas opcionais, todas dependentes de autorização **[CONFIRMAR]**:

- **Last.fm:** marcar em cada ficha "já ouvido" ou "não ouvido", a partir do histórico público do usuário na API do Last.fm.
- **Biblioteca local:** marcar quais discos do dia já estão na biblioteca de áudio do usuário, a partir de uma pasta conectada (só leitura).
- **Playlist do dia:** montar no Apple Music, Qobuz ou Tidal, somente com os álbuns elegíveis confirmados do dia.

Nenhuma dessas camadas altera a seleção de discos nem gera recomendações.

---

## Módulo 10 — Testes, conclusão e auditoria

### 10.1 Conjunto de referência

Antes de rodar o pipeline em produção, montar cerca de 20 fichas conferidas manualmente para 1º e 2 de dezembro, cobrindo:

- casos fáceis (A com fonte primária acessível);
- casos de país ambíguo (Módulo 2.2);
- armadilhas de placeholder (datas "1º de dezembro" que na verdade são só "dezembro");
- tipos limítrofes (ao vivo de arquivo, trilha, split, EP longo);
- discos não anglófonos (Brasil, Japão, Europa continental);
- pelo menos dois discos por década.

Toda mudança no pipeline é testada contra esse conjunto. Divergências precisam ser explicadas antes da publicação.

Além de 1º de dezembro (pior caso de placeholders) e 2 de dezembro, o conjunto inclui um **dia comum do meio do mês** (15 de dezembro), para calibrar o pipeline fora do caso extremo.

### 10.1.1 Auditoria cruzada entre modelos

- Semanalmente, cada modelo audita uma amostra aleatória de 10% das fichas A/B validadas pelo outro (Claude audita o Codex e vice-versa), **sem ver a classificação anterior**: refaz a validação da data, do país e da duração.
- Os resultados vão para `auditoria/cruzada/AAAA-SS.md`, com a taxa de discordância.
- Discordância acima de 3% numa semana suspende a promoção automática para B e leva à revisão das regras da fase em questão, com proposta ao usuário.

### 10.2 Definição de pronto

- **Edição COMPLETA:** todos os candidatos da base para o dia classificados (A/B/C/D); todas as fichas A/B com os campos obrigatórios preenchidos ou com ausência documentada; auditoria 10.3 aprovada.
- **Edição PARCIAL:** qualquer outro caso. O topo da página informa o que falta, em números, e o que impediu a conclusão.
- Nunca chamar de completa uma edição parcial.

### 10.3 Lista de verificação pré-publicação

1. Cobertura por ano e por década, com o teto documental.
2. Cobertura da matriz de gêneros e ramos vazios auditados.
3. Fontes efetivamente consultadas listadas; fontes inacessíveis listadas.
4. Data nacional original de cada ficha, com grau e genealogia.
5. Auditoria de placeholders (obrigatória em edições de dia 1).
6. Minutagem de cada disco, com a fonte.
7. Duplicatas.
8. Todos os campos editoriais.
9. Links verificados, com a data.
10. Exatamente cinco destaques finais.
11. Nenhuma recomendação ou álbum relacionado.
12. Correções registradas.

---

## Módulo 11 — Decisões padrão a confirmar

Aplicadas nesta versão até o usuário decidir:

| # | Questão | Decisão padrão aplicada |
|---|---|---|
| 1 | País de origem de artista radicado no exterior (ex.: Hendrix) | País onde o artista ou grupo estava sediado na época |
| 2 | Álbum colaborativo entre países (ex.: *Getz/Gilberto*) | País do lançamento original, anotando a coautoria |
| 3 | Ao vivo de arquivo | Excluído da contagem principal |
| 4 | Split | Incluído, marcado SPLIT |
| 5 | Trilha sonora original | Incluída, marcada TRILHA; trilha de canções pré-existentes excluída |
| 6 | Gravação de elenco | Incluída, marcada ELENCO |
| 7 | Mixtape de repertório original | Incluída, marcada MIXTAPE |
| 8 | Nova gravação de repertório clássico | Incluída, marcada CLÁSSICO |
| 9 | Disco natalino ou temático | Incluído se cumprir os critérios, marcado TEMÁTICO |
| 10 | Aniversários redondos | 10, 20, 25, 30, 40, 50, 60 |
| 11 | Notas RYM/AOTY sem acesso automatizado | "Não consultado", com consulta manual opcional; rankings indisponíveis sem dados |
| 12 | Discos com data de precisão semanal | Seção própria "Lançados nesta semana", fora da contagem |
| 13 | Discos de 29 de fevereiro em anos comuns | Edição de 28/02, subseção própria, fora da contagem |
| 14 | Camada pessoal (Last.fm, biblioteca local, playlist) | Desligada até autorização |
| 15 | Submeter correções ao MusicBrainz | Só com autorização explícita |

---

## Módulo 12 — Histórico e correções (contexto)

### 12.1 Falhas das tentativas anteriores

- Descoberta de candidatos encerrada antes da validação.
- Amostras de 1 a 26 fichas apresentadas como edição nova.
- Reutilização dos mesmos discos.
- Minutagens sem verificação.
- Décadas puladas, especialmente 1960, 1980 e 1990; concentração nos anos 2010.
- Inclusão de anos 2020 contra o escopo.
- Promessas e justificativas no lugar de pesquisa.
- Exclusão de discos por estética, contra a instrução de apenas adicionar.
- Citações, datas, contagens e minutagens anteriores que não puderam ser verificadas de forma independente. **Nada das edições anteriores é reutilizado como fato sem nova conferência.**

Causa estrutural identificada na v2: pesquisa diária do zero pela web, em escala inviável e com as principais bases inacessíveis à leitura automatizada (Módulo 4.1).

### 12.2 Correções e casos registrados

- *Led Zeppelin II*: considerar o lançamento britânico original (31/10/1969, data indicada pelo usuário, a verificar em fonte primária).
- *Selected Ambient Works 85–92* (Aphex Twin): não omitir nem rebaixar por conveniência; documentar a data e o país da primeira edição.
- *Youthanasia* (Megadeth) e *The Battle of Los Angeles* (Rage Against the Machine): mencionados em correções anteriores, sem registro do motivo; revalidar.
- A relevância histórica de um disco não substitui a validação da data.

### 12.3 Aprendizados

Nos testes de 1º e 2 de dezembro, registros japoneses encontrados em CDJapan, Rakuten e catálogos oficiais mostraram a utilidade de lojas e discografias nacionais. Os resultados antigos não são um catálogo validado.

---

## Módulo 13 — Execução

### 13.1 Instruções gerais

- Executar, não apenas explicar como executaria.
- Trabalhar em lotes por ano e década, mantendo registros intermediários.
- Não enviar listas de candidatos como substituto do relatório, nem amostras visuais repetidas.
- Usar execução longa ou persistência apenas quando existirem de fato, dentro das permissões e limites reais.
- Se limites técnicos impedirem a conclusão: preservar o progresso verificável, identificar com precisão o que falta e publicar como PARCIAL.

### 13.2 Próximas tarefas, em ordem

As tarefas detalhadas ficam em `tarefas/codex/` e `tarefas/claude/`. Resumo:

1. **Fase 0 (Codex):** importar os dumps do MusicBrainz e do Discogs; criar as tabelas de `db/schema.sql`; testar o acesso de rede às fontes do Módulo 5.3 no ambiente onde o pipeline vai rodar.
2. **Medição de viabilidade (Codex):** contar os álbuns elegíveis por precisão de data, por ano, para 1º, 2 e 15 de dezembro (e depois para o ano todo). Publicar a tabela de teto documental em `auditoria/viabilidade.md`.
3. **Extração e fila (Codex):** gerar a fila de validação dos três dias de teste em `fila/pendentes/`.
4. **Conjunto de referência (Claude):** cerca de 20 fichas conferidas manualmente para os três dias de teste, em `auditoria/referencia/`.
5. **Validação da fila (Claude)** dos três dias de teste.
6. **Template visual (Claude desenha, Codex integra):** `template/edicao.html` lendo o JSON do dia.
7. **Edição de 2 de dezembro de 2026:** pelo pipeline, se as etapas 1 a 6 estiverem prontas; caso contrário, em modo de transição (Módulo 4.3), declarada PARCIAL.
8. **Edição de 1º de dezembro de 2026, reconstruída** como teste de estresse de placeholders.
9. **Agendamento** da validação antecipada (D+7 a D+30) e da edição diária às 9h, somente depois de o pipeline passar no conjunto de referência.
10. **Primeira auditoria cruzada** uma semana após o início das edições.

---

## Módulo 14 — Colaboração Claude × Codex

### 14.1 Princípio

Claude e Codex não conversam diretamente. Os dois trabalham no mesmo **repositório Git**, que é a fonte única de verdade, e o usuário coordena. Tudo o que um agente precisa saber do outro está no repositório.

### 14.2 Divisão de trabalho

| Fase | Dono | Apoio |
|---|---|---|
| 0. Base local (dumps, importação, esquema) | Codex | — |
| 1. Extração diária e geração da fila | Codex | — |
| 2. Validação de casos difíceis | Claude | Codex resolve casos que só exigem consulta à base |
| 3. Enriquecimento | Codex (o que tem API ou está na base) | Claude (pesquisa manual do que sobrar) |
| 4. Texto editorial | Claude | — |
| 5. Renderização | Codex (integração ao pipeline) | Claude (design do template) |
| 6. Auditoria pré-publicação | Quem fechar a edição | — |
| Auditoria cruzada semanal | Cada um audita o outro | — |

### 14.3 Propriedade de arquivos

| Caminho | Quem escreve |
|---|---|
| `spec/` | Ninguém altera sem aprovação do usuário (14.5) |
| `db/`, `pipeline/`, `dados/` | Codex |
| `fila/pendentes/` | Codex cria itens; Claude marca como em andamento |
| `fila/resolvidas/` | Quem resolveu o item |
| `edicoes/AAAA-MM-DD/` | Codex gera o JSON; Claude escreve os textos (`textos.json`) |
| `template/` | Claude (design); Codex (integração) |
| `auditoria/` | Os dois, cada um no seu arquivo |
| `tarefas/codex/`, `tarefas/claude/` | O usuário ou o outro agente propõe; o dono executa |
| `HANDOFF.md` | Os dois, sempre acrescentando no topo, nunca apagando |

### 14.4 Passagem de trabalho

- **Antes de começar:** ler o `HANDOFF.md` (entradas recentes), as tarefas abertas na própria pasta e os itens da fila atribuídos a si.
- **Ao terminar:** acrescentar no topo do `HANDOFF.md` uma entrada com data, agente, o que foi feito, o que ficou pendente e por quê, decisões que precisam do usuário e a próxima ação sugerida para o outro agente.
- Commits pequenos e descritivos, com prefixo do agente: `[codex]` ou `[claude]`.

### 14.5 Mudanças nas regras

- Nenhum agente altera `spec/` diretamente. Propostas vão para `spec/propostas/AAAA-MM-DD-assunto.md`, com motivo, texto proposto e impacto.
- O usuário aprova ou recusa. Aprovada, a proposta é aplicada à spec e registrada no Apêndice C.
- Melhorias aditivas de método e edição continuam autorizadas (Módulo 0.3), mas também são registradas como proposta aplicada, para o outro agente saber.

### 14.6 Conflitos entre agentes

Se Claude e Codex discordarem sobre um disco (data, país, elegibilidade), nenhum sobrescreve o outro. O item vai para a fila como `tipo: conflito_agentes`, com os dois argumentos e as fontes, e fica como C até um terceiro passo resolver (nova fonte primária ou decisão do usuário).

---

## Apêndice A — Consulta de referência (esquema do MusicBrainz)

Fatia de 1º de dezembro, 1960–2019, álbuns sem tipos secundários excluídos. `first_release_date` é a data mundial mais antiga; a regra nacional exige cruzar com `release_country` (data por país de cada edição).

```sql
SELECT rg.gid, rg.name, m.first_release_date_year AS ano
FROM release_group rg
JOIN release_group_meta m ON m.id = rg.id
JOIN release_group_primary_type pt ON pt.id = rg.type AND pt.name = 'Album'
WHERE m.first_release_date_month = 12
  AND m.first_release_date_day = 1
  AND m.first_release_date_year BETWEEN 1960 AND 2019
  AND NOT EXISTS (
    SELECT 1 FROM release_group_secondary_type_join j
    JOIN release_group_secondary_type st ON st.id = j.secondary_type
    WHERE j.release_group = rg.id
      AND st.name IN ('Compilation','Demo','Remix','DJ-mix')
  );
```

Ajustes: incluir `Live`, `Soundtrack`, `Mixtape/Street` e `Spokenword` conforme as decisões do Módulo 11; tratar `Live` com a regra de arquivo do Módulo 2.3; aplicar o filtro de precisão e de país pela tabela `release_country`.

## Apêndice B — Esquema mínimo (colunas do CSV)

```
id_projeto, mbid_release_group, mbid_release, discogs_master_id, discogs_release_id,
artista, titulo, titulo_traduzido, tipo, marcacoes,
data_lancamento, precisao_data, pais_lancamento, pais_artista, data_anterior_outro_pais, pais_anterior,
grau_evidencia, fontes_data (url|classe|genealogia|data_acesso; separadas por " ; "),
conflitos, placeholder_auditado (s/n),
formato_primeira_edicao, selo, numero_catalogo, codigo_barras, produtor, posicao_discografia,
duracao_segundos, duracao_formatada, duracao_fonte, num_faixas, num_discos, divergencia_duracao,
generos, generos_fonte,
nota_rym, avaliacoes_rym, data_rym, nota_aoty_critica, nota_aoty_publico, avaliacoes_aoty, data_aoty,
popularidade_alt (plataforma|valor|data),
capa_url, capa_edicao,
link_apple_br, link_qobuz_br, link_tidal_br, link_bandcamp, links_verificados_em,
idade_anos, aniversario_redondo, estreia, ultima_obra_em_vida, premios_listas,
status (A|B|C|D), motivo_status, edicao_publicada, ultima_atualizacao
```

Tabela de correções: `id_projeto, data, campo, valor_antigo, valor_novo, motivo, fonte`.

## Apêndice C — Registro de mudanças

### v2 → v3 (1º/12/2026)

- Validação antecipada (D+7 a D+30) e meta de almanaque dos 366 dias.
- Precisão "semana", hierarquia de data de lançamento para os anos 1960 e 1970 e seção "Lançados nesta semana".
- Regra de 29 de fevereiro.
- Confiabilidade medida das fontes e monitoramento de mudanças nas bases.
- Novas fontes primárias: Hemeroteca Digital da Biblioteca Nacional, Google Books, Trove, Delpher, Gallica, registros de copyright dos EUA, discografias de selos feitas por pesquisadores.
- Log de execução por fase; contribuição de correções ao MusicBrainz (com autorização).
- Contexto editorial com fonte por afirmação; títulos na escrita original.
- Camadas de leitura (abertura, edição completa, arquivo), canal de correções do usuário, capas em cache, cuidado com publicação aberta.
- Camada pessoal opcional (Last.fm, biblioteca local, playlist), desligada até autorização.
- Dia comum (15/12) no conjunto de referência; auditoria cruzada semanal entre modelos.
- Módulo 14: colaboração Claude × Codex.
- Esquema de dados movido para `db/schema.sql` (o Apêndice B segue como referência do CSV).

### v1 → v2

- Reorganização em módulos, com ordem de precedência explícita.
- Escopo fixado em 1960–2019, sem ambiguidade.
- Metas reformuladas (investigação × publicação × conclusão), com teto documental por ano.
- Definição de país de origem, tabela de casos ambíguos e tabela de tipos de lançamento.
- Campo de precisão da data; regra reforçada para dia 1 e 1º de janeiro; sinais de alerta de dia da semana.
- Classes de fonte P/S/T, genealogia e graus A–D redefinidos.
- Nova arquitetura: base persistente a partir dos dumps do MusicBrainz e do Discogs, pipeline em seis fases e modo de transição.
- Matriz de gêneros mantida integralmente, usada como auditoria de lacunas.
- Fontes da v1 mantidas integralmente, com classe e função; acrescentadas Discos do Brasil, Cover Art Archive, API da Apple, Odesli, Last.fm, ListenBrainz e Wikidata; registro das fontes inacessíveis no teste.
- Minutagem com ordem de fontes, tolerância e registro de origem.
- Notas RYM/AOTY tratadas como consulta manual ou "não consultado".
- Design: template fixo + JSON, régua de cobertura, ficha com barra de duração, blocos recolhíveis, filtros, modo escuro e impressão; critérios objetivos para joias, clássicos e rankings.
- Conjunto de referência, definição de pronto e lista de verificação ampliada.
- Falas literais da v1 retiradas da instrução: o conteúdo delas já está nas regras (Módulos 0 a 10), e o histórico está resumido no Módulo 12.

---

Nota de proveniência: a v2 foi produzida a partir da v1 (documento consolidado das conversas anteriores) e de uma análise feita em 1º/12/2026, que incluiu um teste de acesso às fontes no ambiente de pesquisa do Claude. Ela não contém álbuns validados. As datas citadas nos casos de referência são pontos de partida a verificar, não fatos confirmados.
