# 0006 — Foco em rock, metal e anos 80 (decisão do Gabriel, 03/12/2026)

**Dono:** Codex · **Estado:** aberta · **Origem:** pedido do Gabriel ao Codex; notas técnicas do Claude
**Prioridade:** antes da 0005 (ou junto)

## Decisão do Gabriel

- Reduzir a quantidade de discos japoneses e de discos dos anos 2010.
- Focar em **rock, metal e seus subgêneros**.
- Dar foco aos **anos 80**.
- **Sem deixar disco importante de fora.**

Isso substitui, para o modo simples, o princípio antigo de "nenhuma seleção por gênero" (spec v3, Módulo 0). Registrar a mudança no `pipeline/MODO_SIMPLES.md`.

## Três pontos técnicos que decidem se funciona

### 1. Hoje não há gênero nos dados

Nas edições de 02/12 e 03/12, **nenhum** disco tem `generos` preenchido (0 de 454 e 0 de 519). Um filtro por rock/metal precisa primeiro buscar gênero:

- gêneros e tags do release-group (`inc=genres+tags`);
- se vazio, gêneros e tags do artista;
- registrar em `generos` e `generos_fonte` ("release-group", "artista" ou "sem gênero").

Disco **sem gênero** não pode ser descartado automaticamente: muitos álbuns antigos importantes não têm tag no MusicBrainz. Ver ponto 3.

### 2. Os anos 80 estão vazios por causa da regra de data, não por excesso de outros discos

Os anos 80 tiveram só 6 discos em cada dia. Cortar japoneses e anos 2010 **não aumenta** esse número. O que segura os anos 60 a 80 é a exclusão por "edições nacionais com data ausente/parcial podem anteceder a data candidata" e por "nenhum evento no país do artista nessa data". Exemplos: *Rubber Soul* (03/12/1965) e *Cruising With Ruben & the Jets* (02/12/1968).

Proposta para dar foco aos anos 80 sem inventar data:

- incluir os casos de **data nacional incerta** como fichas normais, com a etiqueta **DATA INCERTA** e o motivo visível (o template já mostra `marcacoes` como etiquetas);
- para artistas sem evento no país de origem naquela data, aceitar a data do primeiro lançamento mundial, quando ele for o mais antigo de todos, com a etiqueta **DATA MUNDIAL**;
- se possível, aumentar a profundidade de busca para 1960–1989, onde há menos registros.

### 3. Critério objetivo para "disco importante"

Para não perder clássicos fora de rock/metal nem discos sem gênero cadastrado, sugestão de regra:

1. **Entra sempre:** rock, metal e subgêneros (pelo gênero do disco ou do artista).
2. **Entra também:** qualquer gênero, se o release-group tiver página na Wikipedia ou no Wikidata (relação de URL no MusicBrainz). É um sinal objetivo de relevância, sem gosto pessoal.
3. **Fica de fora:** o resto, incluindo a maior parte dos discos japoneses e dos anos 2010 sem esse sinal. Fora da lista principal, eles podem aparecer resumidos numa seção recolhida "Outros lançamentos do dia", só com artista, título e ano, para nada sumir sem registro.

A regra 2 precisa da confirmação do Gabriel (ver HANDOFF).

## Critério de pronto

- `generos` preenchido em todos os discos possíveis, com fonte.
- Edições de 02/12 e 03/12 refeitas com a nova regra. Mostrar ao Gabriel, antes e depois, a contagem por década, a contagem de discos japoneses e os clássicos recuperados.
- Testes atualizados, log e entrada no HANDOFF.
