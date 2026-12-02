# 0001 — Fase 0: base local

**Dono:** Codex · **Estado:** suspensa por mudança de escopo (Gabriel, 01/12/2026) · **Bloqueia:** somente as fases antigas dependentes de dumps
**Spec:** Módulos 4.2 (Fase 0), 9 e 14

O projeto passou para o modo SIMPLES: `pipeline/edicao_do_dia.py`, API pública, sem servidor ou banco grande. Os passos abaixo são históricos e não devem ser executados. Parciais preservados e sem uso. Esta tarefa não foi concluída; foi suspensa.

## Objetivo

Ter, no ambiente onde o pipeline vai rodar (recomendado: Mac do Gabriel com Codex CLI), uma réplica consultável do MusicBrainz e do Discogs e a base do projeto criada a partir de `db/schema.sql`.

## Passos

1. **Teste de rede.** No ambiente de execução, testar o acesso a: musicbrainz.org (dumps e API), data.discogs.com / dumps do Discogs, api.discogs.com, coverartarchive.org, itunes.apple.com, api.song.link, ws.audioscrobbler.com (Last.fm), worldradiohistory.com, bndigital.bn.gov.br (Hemeroteca Digital). Registrar o resultado (código HTTP ou erro) em `auditoria/logs/AAAA-MM-DD-codex-fase0.md`.
2. **Espaço em disco.** Verificar o espaço livre e estimar o necessário antes de baixar. Se faltar espaço, parar e registrar no `HANDOFF.md`.
3. **MusicBrainz.** Baixar o dump completo mais recente (núcleo + derivados) e importar numa réplica PostgreSQL (`mbdata` ou equivalente). Registrar a data do dump.
4. **Discogs.** Baixar o dump mensal mais recente (releases e masters, no mínimo) e importar (`discogs-xml2db` ou equivalente). Registrar a data do dump.
5. **Base do projeto.** Criar `dados/projeto.sqlite` com `db/schema.sql`.
6. **Ligação MusicBrainz × Discogs.** Criar tabela de correspondência usando, nesta ordem: URLs do Discogs gravadas no MusicBrainz; código de barras; selo + catálogo. Registrar a taxa de correspondência obtida.
7. **Scripts** em `pipeline/`, reexecutáveis, com README curto explicando como atualizar os dumps.

## Critério de pronto

- As duas réplicas respondem a consultas.
- `db/consultas/fatia_do_dia_musicbrainz.sql` roda para 02/12 (mês 12, dia 2) sem erro (ajustar se necessário e registrar o ajuste).
- Log da Fase 0 e entrada no `HANDOFF.md`.

## Não fazer

- Não versionar dumps nem bases no Git.
- Não classificar nenhum disco como A ou B nesta tarefa.
