# 0002 — Medição de viabilidade (teto documental)

**Dono:** Codex · **Estado:** bloqueada por 0001
**Spec:** Módulos 1.3 e 4.2

## Objetivo

Saber, com números, quantos álbuns elegíveis existem por ano para cada dia de teste, e com que precisão de data. Isso define o teto documental realista e substitui suposições sobre a meta de 10 discos por ano.

## Passos

1. Para **01/12, 02/12 e 15/12**, e para cada ano de 1960 a 2019, contar nos dois dumps:
   - candidatos com precisão dia no dia exato (regra nacional e data mundial, separadamente);
   - candidatos em que o dia é 1 (suspeitos de placeholder), só para 01/12;
   - álbuns do mesmo mês com precisão só de mês (para dimensionar o que não pode ser datado ao dia).
2. Repetir, de forma agregada, para os 366 dias (contagem por dia e por década), para ver a distribuição do ano inteiro.
3. Gravar os números na tabela `cobertura` e um resumo legível em `auditoria/viabilidade.md`: tabela por década e por ano para os três dias, observações sobre anos com menos de 10 candidatos e sobre a diferença entre MusicBrainz e Discogs.

## Critério de pronto

`auditoria/viabilidade.md` publicado, com os números reais e as consultas usadas. Entrada no `HANDOFF.md` com a conclusão principal para o Gabriel (ex.: "em 02/12, os anos 1960 têm em média N candidatos com data ao dia").
