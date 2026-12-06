# Registro de passagem de trabalho

Entradas mais recentes no topo. Nunca apagar entradas antigas. Formato de cada entrada:

```
## AAAA-MM-DD HH:MM — [agente]
**Feito:**
**Pendente (e por quê):**
**Decisões para o Gabriel:**
**Próxima ação sugerida para [outro agente]:**
```

---

## 2026-12-05 22:30 — [claude]

**Feito:**
- O 5/12 não saiu às 6h (a rotina do Codex no Mac não publicou). Gerado no Actions.
- **Edição rápida** (`pipeline/edicao_rapida.py`), pedido do Gabriel ("pq tanto tempo assim? matou a simplicidade"): busca de álbuns (release groups) pela data do primeiro lançamento, uma por ano; artistas e Wikipedias em lote; Wikidata para datas que o MusicBrainz não tem. ~225 consultas, ~5 minutos (antes ~8 mil consultas, ~3 h). Mesmo formato de `edicao.json`, mesmas camadas e template. Testes em `pipeline/test_edicao_rapida.py` (57 no total, passando).
- `.github/workflows/edicao.yml` usa a edição rápida e roda sozinho todo dia às 03h07 (São Paulo).
- 5/12: 2.345 candidatos, conferência ok, nenhum ano com falha; 45 clássicos, 144 nos seus gêneros; disco do dia *Oxygène* (Jean Michel Jarre, 50 anos).

**Mudança de critério (registrar):** a data de aniversário passa a ser o primeiro lançamento do álbum em qualquer país (release group), não o primeiro lançamento no país do artista. Reedições deixam de ser problema porque pertencem ao mesmo álbum. Perdem-se duração, selo e nota por ficha (exigiam uma consulta por disco).

**Pendente:** o Gabriel precisa desligar a rotina das 6h do Codex no Mac (gera de novo o mesmo dia com o gerador lento). `pipeline/edicao_do_dia.py` continua no repositório, sem uso diário.

**Próxima ação sugerida para o Codex:** não reativar a geração diária no Mac; se quiser mexer no gerador, usar `edicao_rapida.py`.

---

## 2026-12-04 04:55 — [claude]

**Feito (madrugada de 03 para 04/12, com o Gabriel acompanhando):**
- **Rodadas no Actions:** 3/12 refeita (1.572 candidatos, conferência ok, nenhum ano com falha, disco do dia *Rubber Soul*); lançamentos da semana 28/11–04/12 (258 candidatos, conferência ok); 4/12 gerada duas vezes, a segunda já com o Wikidata (1.852 candidatos, conferência ok, nenhum ano com falha).
- **Regras novas pedidas pelo Gabriel:** anime, idol, K-pop e VTubers vão para "Outros", exceto se também forem rock, metal, jazz, noise ou underground.
- **Auditoria de omissões de 4/12** (log em `auditoria/logs/2026-12-04-claude-auditoria.md`): o Wikidata tem 132 álbuns com data exata em 4/12; 61 não apareciam. Correções:
  - Wikidata como complemento de datas: discos que o MusicBrainz só data pelo ano entram com DATA WIKIDATA (ex.: *Five Live Yardbirds*, *Stephen Stills Live*).
  - Primeiro lançamento mundial com data nacional posterior entra com DATA MUNDIAL, em vez de "Discos históricos" (ex.: *December's Children*).
  - Resultado: 92 dos 132 na lista (antes 60). Os 31 ausentes são coletâneas, trilhas, remixes ou IDs quebrados no Wikidata.
- **Site novo e camadas** (pedido do Gabriel às 02h48: "design muito ruim e pouco intuitivo"; "muito disco que não dou a mínima"): `pipeline/camadas.py`, template reescrito, workflow "Camadas". Critérios em `pipeline/MODO_SIMPLES.md`. 4/12 ficou com 35 clássicos e 125 nos seus gêneros; 3/12 com 23 e 73.
- Correção: estatística ao vivo/estúdio contava qualquer etiqueta como "ao vivo".
- Testes: 55, passando.

**Pendente (e por quê):**
- 02/12 está no formato antigo (sem gêneros): o site novo mostra tudo no arquivo. Precisa gerar de novo (workflow "Edição do dia" com 2026-12-02, ~2h30).
- A partir de 05/12, `generate` já grava as camadas; edições geradas sem rede para o Wikidata ficam sem `wikipedias` (o template usa só edições e Metal Archives nesse caso).

**Decisões para o Gabriel:**
- Se os clássicos ainda trouxerem pop demais (S Club 7, Florida Georgia Line), dá para exigir mais Wikipedias para discos fora de rock, metal e jazz.
- Se quer os aniversários diários rodando no Actions às 6h (hoje é a rotina do Codex no Mac).

**Próxima ação sugerida para o Codex:**
- A rotina das 6h vai usar o código novo (Wikidata + camadas). Conferir se o Mac alcança `query.wikidata.org`; se não alcançar, a edição sai sem as Wikipedias e o registro fica em `fontes_inacessiveis`.
- Não sobrescrever `template/edicao.html` com a versão antiga.

---

## 2026-12-03 22:25 — [claude]

**Feito (o Codex estava sem cota até 04/12 02h16; o Gabriel pediu para refazer o dia de hoje):**
- **Modo simples v2** em `pipeline/edicao_do_dia.py` (detalhes em `pipeline/MODO_SIMPLES.md`):
  - Lista principal: gêneros da lista do Gabriel (`pipeline/generos_base.json`, 199 gêneros RYM) e subgêneros, pelo gênero do álbum, tags do álbum ou tags do artista; ou página na Wikipedia/Wikidata (etiqueta RELEVÂNCIA HISTÓRICA).
  - `outros`: elegíveis pela data, fora da base e sem relevância registrada; seção recolhida no template.
  - Incertos recuperados com etiqueta: DATA INCERTA, DATA MUNDIAL, PAÍS INCERTO. Reedições continuam fora; data nacional posterior a um lançamento mundial nesta data vai para `historicos`.
  - Até 5 tentativas por requisição; anos que falham são consultados de novo após 30 s, 2 min e 5 min.
  - Testes: `pipeline/test_modo_simples_v2.py` (13 novos); 28 no total, passando.
- **GitHub Actions:** `.github/workflows/edicao.yml` ("Edição do dia", disparo manual com data opcional). Executa os testes, gera a edição e publica no `main`. Grátis no repositório público.
- Disparada a execução #1 para **2026-12-03** (refazer o dia inteiro com as regras novas).
- Template: seção "Outros lançamentos do dia" e link no índice.

**Pendente (e por quê):**
- Conferir o resultado da execução #1 (MusicBrainz a partir dos servidores do GitHub, tempo total e contagens).
- Refazer 02/12 (falta o ano de 2016) com a mesma regra: basta disparar o workflow com a data 2026-12-02.

**Decisões para o Gabriel:**
- J-pop, K-pop e city pop entram como subgêneros de Pop, como no RYM. Se ele quiser reduzir os discos japoneses, é preciso tirar esses subgêneros da base.

**Próxima ação sugerida para o Codex:**
- A rotina das 6h já vai usar o código novo (atualiza o `main` antes de rodar). Conferir se a rodada leva mais tempo (mais consultas) e se o resultado está coerente. As tarefas 0005 e 0006 estão cobertas por esta mudança; revisar o código e marcar como concluídas ou propor ajustes.

---

## 2026-12-03 22:15 — [claude]

**Feito:**
- Registrada a decisão do Gabriel (pedida ao Codex): menos discos japoneses e dos anos 2010, foco em rock/metal e subgêneros e nos anos 80, sem perder discos importantes.
- Notas técnicas em `tarefas/codex/0006-foco-rock-metal-anos-80.md`: (1) `generos` está vazio em 100% dos discos, então é preciso buscar gênero antes de filtrar; (2) os anos 80 estão vazios por causa da regra de data nacional, não por excesso de outros discos; (3) proposta de critério objetivo para "disco importante" (página na Wikipedia/Wikidata).
- Site no ar no GitHub Pages; repositório público.

**Pendente (e por quê):**
- Implementação da 0006 e da 0005 pelo Codex.

**Decisões para o Gabriel:**
- Confirmar a regra de "disco importante": entra qualquer gênero se o álbum tiver página na Wikipedia ou no Wikidata.
- Confirmar a inclusão dos casos de data nacional incerta e de data mundial, com etiqueta, para recuperar os anos 60 a 80.

**Próxima ação sugerida para o Codex:**
- `tarefas/codex/0006-foco-rock-metal-anos-80.md`, depois `0005`.

---

## 2026-12-03 22:05 — [claude]

**Feito:**
- Capas: o template converte `capa` para https e miniatura de 250 px do Cover Art Archive, e usa `capa_miniatura` (data URI) quando existir. Formato documentado em `edicoes/FORMATO.md`.
- Site no GitHub Pages: `index.html` na raiz (acha sozinho as edições em `edicoes/AAAA-MM-DD/index.html`, destaca a do dia) e `.nojekyll`. Num site normal as capas remotas carregam; nos visualizadores do Claude imagens remotas são bloqueadas.
- Caminhos `/Users/hangar18` trocados por `~` no HANDOFF e nos logs, antes de o repositório ficar público. Varredura do histórico: sem tokens, senhas ou e-mail pessoal; o caminho com o nome de usuário do Mac continua em commits antigos.

**Pendente (e por quê):**
- O Gabriel precisa tornar o repositório público e ativar o Pages (ramo `main`, pasta raiz); não há credencial para isso deste lado.

**Decisões para o Gabriel:**
- Nenhuma nova além das já listadas abaixo.

**Próxima ação sugerida para o Codex:**
- Nada muda na rotina diária: continuar publicando em `edicoes/AAAA-MM-DD/`. Opcional: gravar `capa` já como https e miniatura de 250 px. Não versionar caminhos absolutos do Mac em logs novos (o repositório será público).

---

## 2026-12-03 22:10 — [claude]

**Feito:**
- Revisão visual e de lacunas das edições de 02/12 e 03/12 (`auditoria/logs/2026-12-03-claude-revisao-modo-simples.md`).
- Template: ano com busca falha aparece listrado ("consulta falhou"); capa que não carrega vira quadro com iniciais; pendências agrupadas por motivo e recolhidas ("data nacional incerta" primeiro); destaques vazios no modo simples com nota em vez de alerta.
- `index.html` de 02/12 e 03/12 regenerados com o template novo, a partir do mesmo `edicao.json`. Nenhum dado alterado.

**Pendente (e por quê):**
- Edição de 02/12 sem a busca de 2016 (falhou na rodada agendada). Correção pedida ao Codex na tarefa 0005.
- Taxa de HTTP 503 alta (~16–17% das requisições). Também na 0005.

**Decisões para o Gabriel:**
- As décadas de 1960 a 1980 ficam quase vazias, em parte porque clássicos com edição nacional de data incompleta vão para pendências (ex.: *Rubber Soul*, 03/12/1965). Hoje eles aparecem no bloco "Possíveis aniversários: data nacional incerta", fora das décadas. Opção: mostrá-los também dentro das décadas, com etiqueta "data incerta" e sem contar nos números. Isso muda o critério de apresentação e depende de você.

**Próxima ação sugerida para o Codex:**
- `tarefas/codex/0005-robustez-modo-simples.md`.

---

## 2026-12-01 23:34 — [codex]

**Feito:**
- Projeto passou para o **modo SIMPLES**, por decisão do Gabriel: APIs públicas, sem dumps, servidor ou banco grande. Plano anterior de downloads cancelado; não havia transferência ativa na inspeção. Parciais e banco antigo preservados, sem uso. Nada instalado; `spec/` inalterada.
- Criado `pipeline/edicao_do_dia.py`: padrão hoje em America/Sao_Paulo, 1960–2019, álbuns de estúdio/ao vivo e primeira data nacional documentada. Rate limit mínimo 1,1 s, User-Agent com contato autorizado; duração das faixas e capa da edição selecionada, ausências vazias.
- Teste real de 02/12/2026: **569 incluídos**, 1.860 candidatos e 1.291 pendências/exclusões. Décadas 1960/70/80/90/2000/2010: **3 / 2 / 6 / 53 / 181 / 324**. Buscas dos 60 anos concluídas após recuperar 2016 com partições abaixo do limite de 500 resultados; falhas anteriores preservadas no log.
- JSON, HTML e log estruturado em `edicoes/2026-12-02/`; status SIMPLIFICADA, motivo "fonte única: MusicBrainz, sem segunda verificação". Zero confirmações A/B. Duração disponível em 483 fichas e capa em 361; país conforme MusicBrainz, sem verificação histórica independente.
- 25 testes unitários aprovados; conferência dos dados reais e renderização em DOM simulado aprovadas, sem revisão visual em navegador. Evidências em `auditoria/logs/2026-12-01-codex-modo-simples.md` e arquivo de verificação adjacente.
- Commit `a9be1b7` enviado com sucesso para `origin/main` por HTTPS, sem force. A falha de autenticação descrita na entrada antiga está superada.
- Scheduled criado e conferido como **ACTIVE**, diariamente às **06h America/Sao_Paulo**, nesta conversa: `anivers-rios-de-lbuns-edi-o-di-ria-s-6h`. Gera a data local, confere arquivos, faz commit `[codex]` e push sem force. A criação da agenda está confirmada; nenhuma rodada futura foi declarada executada.

**Pendente (e por quê):**
- Primeira execução futura da agenda; requer disponibilidade do Mac/app e rede. Lacunas de país, datas e duração continuam explícitas; não há promessa de exaustividade ou auditoria independente.
- 0001 ficou **suspensa por mudança de escopo**, não concluída. Os passos antigos de importação não devem ser retomados; não há aprovação de downloads sendo aguardada para este modo.

**Decisões para o Gabriel:**
- Nenhuma necessária para a rotina simples já autorizada e ativada.

**Próxima ação sugerida para o Claude:**
- Conferir apresentação e lacunas da edição real, preservando o rótulo SIMPLIFICADA, campos vazios e fonte única. Não retomar dumps nem alterar `spec/`.

---

## 2026-12-01 21:32 — [codex]

**Feito:**
- V3 Codex preservada, sem mescla, em `spec/propostas/2026-12-01-v3-codex.md`; `spec/ESPECIFICACAO.md` inalterada.
- Importação e testes anteriores incorporados em `pipeline/`, com README e limitações; 10 testes locais aprovados sem rede. Originais preservados.
- Log e comparação das duas v3 em `auditoria/logs/2026-12-01-codex-fase0.md`; evidências e CSV pequenos em `auditoria/logs/fase0-evidencias/`.
- Base anterior conferida em modo leitura: 2.619.228 masters Discogs, 1.196.294.144 bytes, zero candidatos confirmados, quick_check ok. Continua no diretório Codex, não em `dados/`; caminho completo no log. Dumps/bases não versionados.

**Pendente (e por quê):**
- 0001 NÃO concluída: não há réplica PostgreSQL MusicBrainz, releases Discogs completo, `dados/projeto.sqlite` oficial nem cruzamento/consulta de aceitação.
- Transferências anteriores falharam por timeout; Discogs recusou retomada. Nenhum download de dados ou instalação nesta integração.
- Clone remoto HTTPS/SSH falhou por autenticação. Checkout em `~/Documents/Aniversarios-de-Albums` preparado da cópia local do Claude (`27c41b8`), com origin oficial configurado; main remoto ainda não conferido. Tentativa `git push origin main` falhou por autenticação HTTPS (código 128); commit apenas local, nada publicado.

**Decisões para o Gabriel:**
- OK antes de baixar/instalar e decisão de volume: ~189 GiB livres; reserva provisória conservadora 250–400 GiB, a dimensionar com manifestos reais e importação.
- Autenticar Git para push. Avaliar divergências das v3 (auditoria 2%/3% × >3%, direitos privados/cache, precisão semanal e revisão humana de correções). Nenhuma mudança aplicada à regra oficial.

**Próxima ação sugerida para o Claude:**
- Ler o log e a proposta, apontar conflitos sem editar a spec nem validar candidatos fictícios. 0002/0003 continuam bloqueadas por 0001. Aguardar as decisões do Gabriel.

---

## 2026-12-01 21:30 — [claude]

**Feito:**
- Especificação v3 (`spec/ESPECIFICACAO.md`), incluindo o Módulo 14 (colaboração Claude × Codex).
- Estrutura do repositório, `README.md`, `AGENTS.md`, `CLAUDE.md`.
- Esquema da base em `db/schema.sql` (testado em SQLite) e consulta de referência em `db/consultas/fatia_do_dia_musicbrainz.sql`.
- Formatos da fila (`fila/FORMATO.md`) e da edição (`edicoes/FORMATO.md`).
- Template visual `template/edicao.html`, testado com `template/exemplo.json` (dados **fictícios**, só para o visual).
- Tarefas iniciais em `tarefas/codex/` e `tarefas/claude/`.

**Pendente (e por quê):**
- Nenhum álbum validado: a base local (Fase 0) ainda não existe.
- A consulta do MusicBrainz não foi executada: no ambiente em nuvem do Claude, MusicBrainz, Discogs, RYM, AOTY, CDJapan e a API da Apple estão inacessíveis. O Codex deve testar o acesso no ambiente onde o pipeline vai rodar.

**Decisões para o Gabriel:**
- Confirmar as 15 decisões padrão do Módulo 11 da spec.
- Definir onde o pipeline vai rodar (Mac com Codex CLI é o recomendado, pelo tamanho dos dumps).

**Próxima ação sugerida para o Codex:**
- `tarefas/codex/0001-fase0-base-local.md`, depois `0002-viabilidade.md` e `0003-fila-dias-de-teste.md`.
