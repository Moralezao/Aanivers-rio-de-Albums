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

## 2026-12-01 21:32 — [codex]

**Feito:**
- V3 Codex preservada, sem mescla, em `spec/propostas/2026-12-01-v3-codex.md`; `spec/ESPECIFICACAO.md` inalterada.
- Importação e testes anteriores incorporados em `pipeline/`, com README e limitações; 10 testes locais aprovados sem rede. Originais preservados.
- Log e comparação das duas v3 em `auditoria/logs/2026-12-01-codex-fase0.md`; evidências e CSV pequenos em `auditoria/logs/fase0-evidencias/`.
- Base anterior conferida em modo leitura: 2.619.228 masters Discogs, 1.196.294.144 bytes, zero candidatos confirmados, quick_check ok. Continua no diretório Codex, não em `dados/`; caminho completo no log. Dumps/bases não versionados.

**Pendente (e por quê):**
- 0001 NÃO concluída: não há réplica PostgreSQL MusicBrainz, releases Discogs completo, `dados/projeto.sqlite` oficial nem cruzamento/consulta de aceitação.
- Transferências anteriores falharam por timeout; Discogs recusou retomada. Nenhum download de dados ou instalação nesta integração.
- Clone remoto HTTPS/SSH falhou por autenticação. Checkout em `/Users/hangar18/Documents/Aniversarios-de-Albums` preparado da cópia local do Claude (`27c41b8`), com origin oficial configurado; main remoto ainda não conferido. Tentativa `git push origin main` falhou por autenticação HTTPS (código 128); commit apenas local, nada publicado.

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
