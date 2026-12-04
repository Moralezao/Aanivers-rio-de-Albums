# Aniversários de álbuns

**Site:** https://moralezao.github.io/Aanivers-rio-de-Albums/ (GitHub Pages, ramo main, raiz).

**Modo vigente: SIMPLES**, por decisão do Gabriel em 01/12/2026. Gerar com `python3 pipeline/edicao_do_dia.py` (ou `--data AAAA-MM-DD`). Não usa dumps, servidor ou banco. Veja `pipeline/MODO_SIMPLES.md`; o estado antigo abaixo é histórico.

Relatório diário, em português, dos álbuns (1960–2019) que fazem aniversário no dia. É um projeto de pesquisa documental: todos os discos elegíveis entram, nenhum é escolhido por gosto ou fama, e nenhum dado é inventado.

O projeto é feito por **Claude** e **Codex**, coordenados pelo Gabriel. Os dois trabalham neste repositório, que é a fonte única de verdade.

## Por onde começar

| Quem | Ler primeiro |
|---|---|
| Qualquer pessoa | `spec/ESPECIFICACAO.md` (regras completas) |
| Codex | `AGENTS.md` |
| Claude | `CLAUDE.md` |
| Os dois, antes de cada sessão | `HANDOFF.md` (entradas mais recentes no topo) |

## Estrutura

```
spec/                 Especificação (só muda com aprovação do usuário)
  ESPECIFICACAO.md
  propostas/          Propostas de mudança nas regras
db/                   Esquema da base e consultas de referência        [Codex]
pipeline/             Scripts de importação, extração, enriquecimento    [Codex]
dados/                Base SQLite e dumps brutos (fora do Git)           [Codex]
fila/
  FORMATO.md          Formato dos itens da fila de validação
  pendentes/          Itens a validar (um JSON por item)
  resolvidas/         Itens resolvidos, com fontes e decisão
edicoes/AAAA-MM-DD/   JSON da edição, textos e página gerada
  FORMATO.md          Formato do JSON da edição
template/             Template visual da edição                          [Claude]
tarefas/codex/        Tarefas abertas para o Codex
tarefas/claude/       Tarefas abertas para o Claude
auditoria/            Viabilidade, referência, auditoria cruzada, logs
HANDOFF.md            Registro de passagem de trabalho
```

## Estado anterior à decisão de modo simples (1º/12/2026)

- Especificação v3 pronta.
- Estrutura do repositório, esquema da base, formatos da fila e da edição, e template visual criados por Claude.
- **Próximo passo: Fase 0 pelo Codex** — ver `tarefas/codex/0001-fase0-base-local.md`.
- Nenhum álbum validado ainda. O exemplo em `template/exemplo.json` usa dados **fictícios**, só para testar o visual.
