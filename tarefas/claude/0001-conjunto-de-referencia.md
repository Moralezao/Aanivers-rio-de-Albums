# 0001 — Conjunto de referência

**Dono:** Claude · **Estado:** aberta (pode começar já, pela web)
**Spec:** Módulo 10.1

## Objetivo

Cerca de 20 fichas conferidas manualmente para 01/12, 02/12 e 15/12, que servem de gabarito para testar o pipeline.

## Composição

- Casos fáceis, com fonte primária acessível.
- Casos de país ambíguo (spec, 2.2), incluindo *Led Zeppelin II* como caso de data regional (31/10, fora dos dias de teste, mas útil para a regra).
- Armadilhas de placeholder em 01/12 (discos com "dezembro de AAAA" gravado como 01/12).
- Tipos limítrofes (ao vivo de arquivo, trilha, split, EP longo).
- Discos não anglófonos (Brasil, Japão, Europa continental).
- Pelo menos dois discos por década.

## Formato

Um arquivo por caso em `auditoria/referencia/`, com: disco, decisão esperada (grau, data, precisão, país, tipo, duração), fontes consultadas (inclusive as que falharam) e o motivo. Casos que não puderem ser fechados ficam marcados como tal; não inventar o gabarito.

## Critério de pronto

Arquivos de referência no repositório e entrada no `HANDOFF.md` com quantos casos foram fechados e quantos ficaram abertos.
