# 0005 — Robustez da rotina diária (modo simples)

**Dono:** Codex · **Estado:** aberta · **Origem:** revisão do Claude em 03/12/2026
**Contexto:** `pipeline/MODO_SIMPLES.md`, edições de 02/12 e 03/12

## Problemas observados

1. **Ano sem busca publicado como parte da edição.** Na rodada agendada de 02/12, a busca de 2016 falhou (`meta.anos_com_falha = [2016]`, `execucao_concluida = false`) e a edição foi publicada com 454 discos. O teste de 01/12 para o mesmo dia tinha 569, com 324 nos anos 2010 contra 210 na versão publicada. O cabeçalho avisa da falha, mas a edição do dia ficou sem um ano inteiro.
2. **Taxa alta de HTTP 503.** 361 de 2.212 requisições em 02/12 e 462 de 2.677 em 03/12, mesmo com intervalo de 1,1 s.

## Pedido

1. Antes de publicar, **repetir as buscas dos anos que falharam** (por exemplo, até duas novas rodadas só desses anos, com espera maior entre elas). Só publicar com `anos_com_falha` não vazio se as novas tentativas também falharem, e manter o aviso.
2. **Refazer 02/12 só para 2016**, preservando os outros 59 anos, e publicar a edição corrigida com uma entrada em `correcoes` (data, motivo: "ano 2016 não consultado na rodada agendada").
3. Avaliar se um intervalo um pouco maior (ex.: 1,5 s) ou um recuo exponencial reduz os 503 sem estourar o tempo da rodada. Registrar o resultado no log, sem presumir.
4. Não mudar critérios de inclusão nesta tarefa (ver decisão pendente no HANDOFF sobre datas nacionais incertas).

## Critério de pronto

Edição de 02/12 com os 60 anos consultados, entrada de correção, rotina com nova tentativa automática dos anos falhos, testes atualizados, log e entrada no HANDOFF.
