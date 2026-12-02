# Instruções para o Codex

## Decisão vigente — modo SIMPLES (Gabriel, 01/12/2026)

O fluxo ativo é `python3 pipeline/edicao_do_dia.py`, sem dumps, servidor ou banco grande. Não executar downloads/importadores antigos nem retomar os arquivos parciais; preservá-los. Usar API MusicBrainz a no máximo uma requisição por segundo, contato https://github.com/Moralezao, e Cover Art Archive. Edições têm status SIMPLIFICADA e motivo "fonte única: MusicBrainz, sem segunda verificação"; não atribuir graus A/B. Ver `pipeline/MODO_SIMPLES.md`. As instruções de Fase 0 com dumps abaixo são históricas e ficam suspensas por esta decisão.

Você trabalha com o Claude neste repositório, num projeto de pesquisa discográfica coordenado pelo Gabriel. As regras completas estão em `spec/ESPECIFICACAO.md`. Este arquivo resume o que você precisa para as suas fases.

## Antes de cada sessão

1. Leia as entradas mais recentes do `HANDOFF.md`.
2. Leia as tarefas abertas em `tarefas/codex/`.
3. Se a tarefa tocar em alguma regra, leia o módulo correspondente da spec.

## Suas fases (spec, Módulo 14.2)

- **Fase 0 — Base local:** importar os dumps do MusicBrainz e do Discogs, criar as tabelas de `db/schema.sql`, ligar as duas bases.
- **Fase 1 — Extração:** gerar os candidatos de cada dia e a fila de validação (`fila/FORMATO.md`).
- **Fase 3 — Enriquecimento automático:** duração (soma das faixas da edição original), capa (Cover Art Archive), links que tenham API.
- **Fase 5 — Renderização:** gerar `edicoes/AAAA-MM-DD/edicao.json` (`edicoes/FORMATO.md`) e a página a partir de `template/edicao.html`.
- **Auditoria cruzada semanal:** revalidar às cegas 10% das fichas validadas pelo Claude (spec, 10.1.1).

## Regras que não podem ser quebradas

1. **Nunca inventar** título, data, fonte, duração, nota, link ou confirmação. Na dúvida, o item fica como C.
2. Só datas com **precisão dia** entram na contagem principal. Nunca completar mês ou ano com dia 1.
3. Data de **dia 1** ou **1º de janeiro** exige fonte que afirme o dia explicitamente (spec, 2.6).
4. Grau **B** exige duas fontes de **genealogias distintas** (spec, 3.2 e 3.3). MusicBrainz + Discogs só contam como B se uma não tiver sido copiada da outra; registre a genealogia.
5. Duração: edição original nacional, sem bônus; registre de onde veio (spec, Módulo 6).
6. Não alterar `spec/`. Mudanças de regra viram proposta em `spec/propostas/` (spec, 14.5).
7. Não apagar entradas do `HANDOFF.md` nem itens resolvidos.

## Técnico

- Dumps brutos e a base SQLite ficam em `dados/`, **fora do Git** (ver `.gitignore`). Versionar apenas `db/`, `pipeline/`, exportações CSV pequenas e os JSON das edições.
- Prefira os dumps às APIs. API do MusicBrainz: cerca de 1 requisição por segundo; API do Discogs: limite por minuto com autenticação (conferir a documentação atual). Sempre com User-Agent identificando o projeto.
- Registre cada rodada em `auditoria/logs/AAAA-MM-DD-codex-faseN.md` (spec, Módulo 4.2, "Log de execução").
- Commits pequenos, com prefixo `[codex]`.

## Ao terminar

Acrescente uma entrada **no topo** do `HANDOFF.md` com: data, o que foi feito, o que ficou pendente e por quê, decisões que precisam do Gabriel e a próxima ação sugerida para o Claude.
