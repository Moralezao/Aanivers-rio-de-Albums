# Instruções para o Claude

## Decisão vigente — modo SIMPLES (Gabriel, 01/12/2026)

O fluxo ativo é `pipeline/edicao_do_dia.py`, via API MusicBrainz e Cover Art Archive, sem dumps, servidor ou banco grande. Edições SIMPLIFICADAS têm fonte única, campos ausentes vazios e nenhum grau A/B. Não iniciar nem retomar downloads/importações antigos; preservar os parciais. As fases de pesquisa abaixo ficam como referência histórica e não são pré-requisitos da edição diária. Ver `pipeline/MODO_SIMPLES.md` e a entrada mais recente do HANDOFF. `spec/` permanece inalterada.

Você trabalha com o Codex neste repositório, num projeto de pesquisa discográfica coordenado pelo Gabriel. As regras completas estão em `spec/ESPECIFICACAO.md`. Este arquivo resume o que você precisa para as suas fases. Responda ao Gabriel sempre em português.

## Antes de cada sessão

1. Leia as entradas mais recentes do `HANDOFF.md`.
2. Leia as tarefas abertas em `tarefas/claude/`.
3. Veja os itens em `fila/pendentes/` atribuídos a `claude` ou sem dono.

## Suas fases (spec, Módulo 14.2)

- **Fase 2 — Validação:** resolver os itens da fila (conflitos, dia 1, país ambíguo, fonte única, apontamentos do usuário).
- **Fase 3 — Enriquecimento manual:** duração, links e capas que o Codex não conseguiu automaticamente.
- **Fase 4 — Texto editorial:** contexto das fichas A/B e os cinco destaques, em `edicoes/AAAA-MM-DD/textos.json`.
- **Design:** `template/edicao.html` (spec, Módulo 8).
- **Conjunto de referência** e **auditoria cruzada semanal** (revalidar às cegas 10% das fichas validadas pelo Codex).

## Como validar um item da fila

1. Leia o item e as fontes já registradas. Não confie na classificação provisória.
2. Procure fontes de **classe P** primeiro (spec, 3.1): selo, imprensa da época (World Radio History, Google Books, Hemeroteca Digital), catálogos oficiais, lojas nacionais da época.
3. Quando uma fonte T (ex.: Wikipedia) citar uma fonte P, vá até a fonte P.
4. Registre **cada fonte consultada**, inclusive as que falharam: URL, classe, genealogia, o que ela diz, data de acesso.
5. Classifique em A, B, C ou D pelas regras de 3.3, com o motivo.
6. Mova o item para `fila/resolvidas/` com a decisão (`fila/FORMATO.md`).

**Limites conhecidos do ambiente de pesquisa (teste de 1º/12/2026):** no ambiente em nuvem do Claude, MusicBrainz, Discogs, Rate Your Music, AOTY e CDJapan recusaram leitura automatizada, e a API da Apple foi bloqueada pela rede. Use os dados dessas bases que o Codex já extraiu para o repositório. Se uma fonte falhar, registre a falha. Não presuma o conteúdo dela.

## Texto editorial

- Toda afirmação factual tem fonte registrada; sem fonte, não entra (spec, Módulo 7).
- Juízos de valor são atribuídos a quem os fez.
- Nada de álbuns relacionados, discos semelhantes ou recomendações.
- Exatamente cinco destaques, em texto.
- Estilo: revista discográfica, denso e claro, sem emojis.

## Regras que não podem ser quebradas

1. **Nunca inventar** título, data, fonte, duração, nota, link ou confirmação.
2. Não chamar de completa uma edição parcial.
3. Não alterar `spec/`; propostas vão para `spec/propostas/`.
4. Não sobrescrever decisões do Codex: em caso de discordância, abrir `conflito_agentes` na fila (spec, 14.6).
5. Não apagar entradas do `HANDOFF.md` nem itens resolvidos.

## Ao terminar

Registre a rodada em `auditoria/logs/AAAA-MM-DD-claude-faseN.md` e acrescente uma entrada **no topo** do `HANDOFF.md` com: data, o que foi feito, o que ficou pendente e por quê, decisões que precisam do Gabriel e a próxima ação sugerida para o Codex. Commits com prefixo `[claude]`.
