# 0004 — Integrar o template ao pipeline

**Dono:** Codex · **Estado:** aberta (pode começar após 0001)
**Spec:** Módulo 8 e `edicoes/FORMATO.md`

## Objetivo

Gerar `edicoes/AAAA-MM-DD/edicao.json`, `edicao.csv` e `index.html` a partir da base.

## Passos

1. Script que monta `edicao.json` no formato de `edicoes/FORMATO.md`, mesclando `textos.json` do Claude.
2. `index.html`: copiar `template/edicao.html` e embutir o JSON no elemento `<script id="dados-edicao" type="application/json">` (o template também aceita `?dados=caminho.json` para testes).
3. Copiar as miniaturas das capas para `edicoes/AAAA-MM-DD/capas/`.
4. Testar com `template/exemplo.json` antes de usar dados reais.

## Critério de pronto

Uma edição de teste gerada e aberta no navegador sem erros no console.
