# Formato da edição

Cada edição fica em `edicoes/AAAA-MM-DD/`:

| Arquivo | Quem gera | Conteúdo |
|---|---|---|
| `textos.json` | Claude | Contexto de cada ficha, cinco destaques, notas de abertura |
| `edicao.json` | Codex | Tudo o que o template lê (dados da base + `textos.json` mesclado) |
| `edicao.csv` | Codex | Exportação da vista `v_exportacao` filtrada pela edição |
| `index.html` | Codex | `template/edicao.html` com o `edicao.json` embutido |

O template lê **um único arquivo**, `edicao.json`. Um exemplo completo, com dados fictícios, está em `template/exemplo.json`.

## `textos.json`

```json
{
  "edicao": "2026-12-02",
  "abertura": "Parágrafo curto de abertura (opcional).",
  "fichas": {
    "<id_projeto>": {
      "contexto": [
        {"texto": "Frase factual.", "tipo": "fato", "fonte_id": 123},
        {"texto": "Frase de juízo.", "tipo": "juizo", "atribuido_a": "crítica X, 1970", "fonte_id": 124}
      ],
      "faixas_essenciais": ["Faixa 1", "Faixa 2"]
    }
  },
  "destaques": [
    {"id_projeto": "<id>", "titulo": "Título do destaque", "texto": "Texto do destaque."}
  ]
}
```

`destaques` tem exatamente cinco itens. Toda frase de `contexto` aponta para uma fonte registrada (spec, Módulo 7).

## `edicao.json` (campos de topo)

| Campo | Tipo | Descrição |
|---|---|---|
| `meta` | objeto | `data` (AAAA-MM-DD), `data_extenso`, `status` (COMPLETA/PARCIAL), `motivo_parcial`, `versao_spec`, `gerada_em`, `exemplo` (true só no arquivo de exemplo) |
| `cobertura` | lista | Um item por ano 1960–2019: `ano`, `candidatos`, `confirmados`, `pendentes`, `precisao_dia` |
| `estatisticas` | objeto | `confirmados`, `por_grau` {A,B}, `por_decada`, `por_pais`, `por_tipo`, `candidatos_analisados`, `rejeitados_placeholder`, `duracao_total_segundos`, `ate_35_min`, `acima_60_min` |
| `discos` | lista | Fichas da contagem principal (A/B), formato abaixo |
| `historicos` | lista | Discos históricos (data regional anterior), mesmo formato |
| `semanais` | lista | Lançados nesta semana (precisão semana) |
| `nascidos_29_fev` | lista | Só em 28/02 de anos comuns |
| `rankings` | objeto | Cada ranking: `{"disponivel": bool, "motivo": str, "itens": [...]}` |
| `destaques` | lista | Os cinco destaques de `textos.json` |
| `pendencias` | lista | `{artista, titulo, ano, motivo, proxima_fonte}` |
| `lacunas` | lista | `{escopo, descricao, fontes_tentadas}` |
| `correcoes` | lista | `{data, disco, campo, antes, depois, motivo}` |
| `fontes_consultadas` | lista | Nomes das fontes efetivamente consultadas na edição |
| `fontes_inacessiveis` | lista | `{fonte, erro}` |

## Ficha (`discos[]`)

```json
{
  "id_projeto": "mbrg-...",
  "artista": "…", "artista_original": null,
  "titulo": "…", "titulo_original": null, "titulo_traducao": null,
  "data": "1969-12-02", "ano": 1969, "idade": 57, "redondo": false,
  "pais_lancamento": "GB", "pais_artista": "GB",
  "data_anterior": null,
  "grau": "B", "marcacoes": ["AO VIVO"],
  "generos": ["…"],
  "duracao_segundos": 2444, "duracao_fonte": "…", "divergencia_duracao": null,
  "num_faixas": 9, "num_discos": 1,
  "selo": "…", "catalogo": "…", "codigo_barras": null, "formato": "LP",
  "produtor": "…", "posicao_discografia": "2º álbum de estúdio",
  "capa": "capas/mbrg-....jpg", "capa_edicao": "primeira edição",
  "notas": [{"plataforma": "RYM", "tipo": "publico", "valor": 3.9, "escala": "0-5", "num": 12000, "data": "2026-12-01"}],
  "links": {"apple_music": null, "qobuz": null, "tidal": null, "bandcamp": null, "verificado_em": null},
  "contexto": [{"texto": "…", "fonte": "Nome da fonte"}],
  "faixas_essenciais": [],
  "fontes_data": [{"nome": "…", "classe": "P", "url": "…"}],
  "conflitos": null,
  "diferencas_streaming": null,
  "estreia": false, "ultima_obra_em_vida": false, "premios_listas": null
}
```

Campos não consultados ficam `null` e o template mostra "não consultado". Nunca preencher com estimativa.

## Modo SIMPLES — decisão Gabriel, 01/12/2026

Mantém o formato acima, com `meta.status = "SIMPLIFICADA"` e `meta.motivo_parcial = "fonte única: MusicBrainz, sem segunda verificação"`. `discos` contém seleções da API, sem confirmação independente: `grau = null`, `estatisticas.confirmados = 0`, `por_grau = {A:0,B:0}`. As contagens do modo simples são `estatisticas.incluidos`, `estatisticas.por_decada` e `cobertura[].incluidos`. O template usa esses campos quando o status é SIMPLIFICADA. Não preencher cinco destaques, notas, links ou contexto sem dados; listas ficam vazias.

`meta.execucao_concluida` e `meta.anos_com_falha` distinguem consulta concluída de falha; não significam cobertura discográfica completa. `execucao.json` contém as requisições e falhas reais. `capa` é URL retornada pelo Cover Art Archive para a edição selecionada, sem baixar imagem para Git. Falta de capa retorna null.

## Capas embutidas (03/12/2026)

Os visualizadores do Claude (chat e páginas publicadas) só exibem imagens embutidas no arquivo; imagens de outros sites não carregam. Por isso cada ficha pode ter `capa_miniatura`: data URI JPEG (`data:image/jpeg;base64,...`) da miniatura de 250 px do Cover Art Archive, reduzida a 160 px. O template usa `capa_miniatura` quando existe e, senão, `capa` (convertida para https e miniatura de 250 px). `capa` continua guardando a URL original. Imagens soltas não vão para o Git.
