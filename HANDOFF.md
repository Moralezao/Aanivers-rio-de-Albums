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
