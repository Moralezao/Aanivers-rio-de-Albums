# Formato da fila de validação

Cada item é um arquivo JSON em `fila/pendentes/`, nomeado `AAAA-MM-DD__<id_projeto>__<tipo>.json`, onde a data é a da **edição** a que o item serve. Ao ser resolvido, o arquivo é movido para `fila/resolvidas/` com o bloco `resolucao` preenchido. Itens nunca são apagados.

## Tipos de item

| `tipo` | Quando é criado | Prioridade padrão |
|---|---|---|
| `apontamento_usuario` | O Gabriel apontou um problema numa ficha | 1 |
| `conflito_agentes` | Claude e Codex discordam (spec, 14.6) | 1 |
| `conflito_data` | Fontes discordam na data ou no país | 2 |
| `placeholder` | Data em dia 1 ou 1º de janeiro sem fonte que afirme o dia (spec, 2.6) | 2 |
| `pais_ambiguo` | País do artista ≠ país do lançamento, XW/XE, colaboração entre países | 2 |
| `edicao_anterior_incompleta` | Existe edição anterior no mesmo país sem data completa | 2 |
| `tipo_limitrofe` | Ao vivo de arquivo, trilha, split, EP longo, mixtape (spec, 2.3) | 3 |
| `fonte_unica` | Só uma fonte, ou fontes da mesma genealogia | 3 |
| `mudanca_base` | Um dump novo alterou um disco já publicado (spec, 3.7) | 2 |
| `enriquecimento` | Falta duração, capa ou link que o Codex não conseguiu automaticamente | 4 |
| `promocao_a` | Disco B que pode subir a A com fonte primária | 5 |

Prioridade: 1 = mais urgente.

## Estrutura

```json
{
  "id": "2026-12-02__mbrg-00000000-0000-0000-0000-000000000000__placeholder",
  "edicao": "2026-12-02",
  "tipo": "placeholder",
  "prioridade": 2,
  "dono": "claude",
  "estado": "pendente",
  "criado_por": "codex",
  "criado_em": "2026-12-01T22:00:00-03:00",

  "disco": {
    "id_projeto": "mbrg-00000000-0000-0000-0000-000000000000",
    "artista": "EXEMPLO — Artista",
    "titulo": "EXEMPLO — Título",
    "pais_artista": "GB",
    "tipos_secundarios": []
  },

  "estado_atual": {
    "data_lancamento": "1969-12-01",
    "precisao_data": "dia",
    "pais_lancamento": "GB",
    "grau_provisorio": "C"
  },

  "fontes_registradas": [
    {
      "nome_fonte": "MusicBrainz (dump 2026-11-29)",
      "url": "https://musicbrainz.org/release-group/...",
      "classe": "S",
      "genealogia": "desconhecida (sem nota de fonte na edição)",
      "campo": "data",
      "valor": "1969-12-01"
    }
  ],

  "pergunta": "A data 01/12/1969 é real ou um placeholder de 'dezembro de 1969'? Procurar fonte que afirme o dia.",

  "resolucao": null
}
```

## Bloco `resolucao` (preenchido por quem resolve)

```json
"resolucao": {
  "grau": "C",
  "data_lancamento": "1969-12",
  "precisao_data": "mes",
  "pais_lancamento": "GB",
  "motivo": "Nenhuma fonte afirma o dia. Anúncio na imprensa britânica indica apenas 'dezembro'. Rejeitado como placeholder.",
  "fontes_consultadas": [
    {
      "nome_fonte": "Record Mirror, 1969-12-06 (World Radio History)",
      "url": "https://...",
      "classe": "P",
      "genealogia": "original",
      "campo": "data",
      "valor": "1969-12 (sem dia)",
      "trecho": "paráfrase curta do que a fonte diz",
      "sucesso": true
    },
    {
      "nome_fonte": "Discogs",
      "url": "https://www.discogs.com/...",
      "classe": "S",
      "sucesso": false,
      "erro": "leitura bloqueada no ambiente"
    }
  ],
  "discordancias_fonte": [
    {"fonte_desmentida": "MusicBrainz", "fonte_que_desmentiu": "Record Mirror", "tipo_erro": "placeholder"}
  ],
  "resolvido_por": "claude",
  "resolvido_em": "2026-12-02T07:40:00-03:00"
}
```

## Regras

- Ao começar um item, mude `estado` para `em_andamento` e preencha `dono`. Itens em andamento há mais de 48 h sem entrada no `HANDOFF.md` podem ser assumidos pelo outro agente.
- **Toda** fonte tentada entra em `fontes_consultadas`, inclusive as que falharam.
- O Codex importa as resoluções para a base (`discos`, `fontes`, `discordancias_fonte`, `correcoes`).
- Os valores de exemplo acima são fictícios e servem só para mostrar o formato.
