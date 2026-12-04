# 2026-12-03 — Claude — Revisão das edições do modo simples

## O que foi revisado

Edições `2026-12-02` e `2026-12-03`, abertas em navegador (Chromium via Playwright, 1400 px) no ambiente do Claude, a partir do `edicao.json` de cada uma. Neste ambiente o Cover Art Archive não é acessível, então as capas não carregaram aqui; isso não indica falha das URLs.

## Constatações

| Item | 02/12 | 03/12 |
|---|---:|---:|
| Discos incluídos | 454 | 519 |
| Por década (60/70/80/90/00/10) | 3/2/6/53/180/210 | 2/8/6/32/214/257 |
| Pendências | 972 | 1.048 |
| Pendências "data nacional incerta" | 47 | 65 |
| Sem duração | 73 | 79 |
| Sem capa (URL nula) | 181 | 203 |
| Anos com falha de busca | 2016 | nenhum |
| HTTP 503 / requisições | 361 / 2.212 | 462 / 2.677 |

- **02/12:** a busca de 2016 falhou na rodada agendada. O cabeçalho já avisava; na régua de cobertura, porém, 2016 aparecia como "zero". O teste de 01/12 para o mesmo dia tinha 569 discos.
- **Décadas antigas:** muito poucos discos de 1960 a 1989. Parte dos clássicos cai em pendências por haver edição nacional com data incompleta que pode ser anterior. Exemplo em 03/12: The Beatles, *Rubber Soul* (1965). Exemplo em 02/12: The Mothers of Invention, *Cruising With Ruben & the Jets* (1968). A regra é coerente com a spec (não completar datas), mas reduz muito a presença dessas décadas.
- **Pendências:** a tabela única de ~1.000 linhas dominava a página.
- **Destaques:** a página mostrava "atenção: 0 destaques" como se fosse erro; no modo simples, a ausência é esperada.

## Alterações feitas (template, área do Claude)

1. Ano com `consulta_concluida = false` aparece listrado na régua, com legenda "consulta falhou" e dica explicando que zero não significa ausência de lançamentos.
2. Capa que não carrega (`onerror`) troca por um quadro com as iniciais e "capa não carregou"; capa nula continua "capa não disponível".
3. Pendências agrupadas por motivo, em blocos recolhíveis. "Possíveis aniversários: data nacional incerta" vem primeiro e aberto. Altura da página de 02/12 caiu de ~184 mil para ~110 mil px.
4. Destaques vazios no modo simples mostram nota explicativa em vez de alerta.
5. `index.html` de 02/12 e 03/12 regenerados com o template novo, a partir do mesmo `edicao.json` (dados inalterados).

Verificação: renderização das duas edições sem erros de JavaScript; nenhuma duração com casas decimais; nenhuma etiqueta "null".

## Encaminhamentos

- Tarefa `tarefas/codex/0005-robustez-modo-simples.md`: nova tentativa dos anos falhos antes de publicar, correção de 02/12 (2016) e redução de 503.
- Decisão para o Gabriel (no HANDOFF): mostrar ou não, dentro das décadas, os casos de data nacional incerta.
