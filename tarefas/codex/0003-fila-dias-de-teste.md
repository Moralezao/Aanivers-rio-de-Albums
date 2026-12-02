# 0003 — Extração e fila dos dias de teste

**Dono:** Codex · **Estado:** bloqueada por 0001
**Spec:** Módulos 2, 3, 4.2 (Fase 1) e `fila/FORMATO.md`

## Objetivo

Gerar os candidatos de 01/12, 02/12 e 15/12, aplicar os filtros e a classificação provisória, e criar a fila de validação para o Claude.

## Passos

1. Rodar a fatia do dia nas duas bases e unir os resultados por correspondência.
2. Aplicar os filtros de tipo (spec, 2.3) e resolver o país do artista pela hierarquia de áreas do MusicBrainz.
3. Inserir os candidatos em `discos` com grau C e registrar as fontes (MusicBrainz e Discogs) em `fontes`, com genealogia quando houver nota de fonte na edição.
4. Classificação provisória automática:
   - **B provisório:** MusicBrainz e Discogs concordam ao dia e no país, a data não é dia 1, e nenhuma das entradas cita a outra como fonte. Mesmo assim, entra na amostra de auditoria.
   - **C** em todos os outros casos, com item de fila do tipo correspondente.
5. Calcular a duração pela soma das faixas da edição original (Fase 3 automática) e buscar a capa no Cover Art Archive.
6. Gerar os itens em `fila/pendentes/` com `dono: "claude"` para os tipos de validação, e `dono: "codex"` para `enriquecimento` que ainda possa ser automatizado.

## Critério de pronto

Fila gerada para os três dias, com contagem por tipo no log e no `HANDOFF.md`.
