-- Esquema da base do projeto Aniversários de álbuns (SQLite)
-- Spec: Módulos 3, 6, 7 e 9. Os dumps brutos do MusicBrainz e do Discogs ficam
-- em bases separadas (dados/), fora do Git. Estas tabelas guardam o que o projeto
-- decidiu e por quê.

PRAGMA foreign_keys = ON;

-- Um registro por álbum candidato ou validado
CREATE TABLE IF NOT EXISTS discos (
  id_projeto            TEXT PRIMARY KEY,          -- ex.: mbrg-<uuid> ou dgm-<id>
  mbid_release_group    TEXT,
  mbid_release          TEXT,                      -- edição original nacional
  discogs_master_id     INTEGER,
  discogs_release_id    INTEGER,
  artista               TEXT NOT NULL,
  artista_escrita_orig  TEXT,
  titulo                TEXT NOT NULL,
  titulo_escrita_orig   TEXT,
  titulo_romanizado     TEXT,
  titulo_traduzido      TEXT,
  tipo                  TEXT NOT NULL DEFAULT 'estudio'
                        CHECK (tipo IN ('estudio','ao_vivo','colaboracao','split','trilha',
                                        'elenco','mixtape','classico','outro')),
  marcacoes             TEXT NOT NULL DEFAULT '[]', -- JSON: ["AO VIVO","TEMÁTICO",...]
  data_lancamento       TEXT,                      -- AAAA-MM-DD, AAAA-MM ou AAAA
  precisao_data         TEXT CHECK (precisao_data IN ('dia','semana','mes','ano')),
  semana_inicio         TEXT,                      -- se precisão = semana
  dia_mes               TEXT GENERATED ALWAYS AS (
                          CASE WHEN precisao_data = 'dia' THEN substr(data_lancamento, 6, 5) END
                        ) STORED,                  -- MM-DD, só para precisão dia
  ano                   INTEGER GENERATED ALWAYS AS (CAST(substr(data_lancamento, 1, 4) AS INTEGER)) STORED,
  pais_lancamento       TEXT,                      -- ISO 3166-1 alfa-2
  pais_artista          TEXT,
  data_anterior_outro_pais TEXT,
  pais_anterior         TEXT,
  grau                  TEXT NOT NULL DEFAULT 'C' CHECK (grau IN ('A','B','C','D')),
  motivo_grau           TEXT,
  placeholder_auditado  INTEGER NOT NULL DEFAULT 0, -- 1 = regra 2.6 aplicada
  formato_primeira_edicao TEXT,
  selo                  TEXT,
  numero_catalogo       TEXT,
  codigo_barras         TEXT,
  produtor              TEXT,
  posicao_discografia   TEXT,
  duracao_segundos      INTEGER,
  duracao_fonte         TEXT,                      -- ex.: 'MusicBrainz TOC', 'rótulo LP via Discogs'
  divergencia_duracao   TEXT,
  num_faixas            INTEGER,
  num_discos            INTEGER,
  generos               TEXT NOT NULL DEFAULT '[]', -- JSON
  generos_fonte         TEXT,
  capa_url_origem       TEXT,
  capa_arquivo          TEXT,                      -- caminho da miniatura em cache
  capa_edicao           TEXT,                      -- 'primeira edição' ou outra, explicada
  estreia               INTEGER,                   -- 1/0/NULL (desconhecido)
  ultima_obra_em_vida   INTEGER,
  premios_listas        TEXT,
  mb_edicao_submetida   TEXT,                      -- id de correção enviada ao MusicBrainz
  criado_em             TEXT NOT NULL DEFAULT (datetime('now')),
  atualizado_em         TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_discos_dia ON discos(dia_mes, ano);
CREATE INDEX IF NOT EXISTS idx_discos_grau ON discos(grau);

-- Cada fonte consultada, inclusive as que falharam
CREATE TABLE IF NOT EXISTS fontes (
  id               INTEGER PRIMARY KEY,
  id_projeto       TEXT NOT NULL REFERENCES discos(id_projeto),
  campo            TEXT NOT NULL,   -- 'data','pais','duracao','edicao','tipo','contexto',...
  nome_fonte       TEXT NOT NULL,   -- ex.: 'Billboard 1969-11-08 p.45 (World Radio History)'
  url              TEXT,
  classe           TEXT CHECK (classe IN ('P','S','T')),
  genealogia       TEXT,            -- de onde a fonte tirou o dado; 'original' se for primária
  valor            TEXT,            -- o que a fonte afirma (ex.: '1969-10-31')
  trecho           TEXT,            -- citação curta ou paráfrase do que sustenta o valor
  sucesso          INTEGER NOT NULL DEFAULT 1, -- 0 = consulta falhou
  erro             TEXT,
  consultado_em    TEXT NOT NULL DEFAULT (datetime('now')),
  agente           TEXT NOT NULL CHECK (agente IN ('claude','codex','usuario'))
);
CREATE INDEX IF NOT EXISTS idx_fontes_disco ON fontes(id_projeto, campo);

-- Faixas da edição original (base da minutagem)
CREATE TABLE IF NOT EXISTS faixas (
  id_projeto        TEXT NOT NULL REFERENCES discos(id_projeto),
  disco_num         INTEGER NOT NULL DEFAULT 1,
  posicao           TEXT NOT NULL,   -- 'A1', '1', '2-03'...
  titulo            TEXT,
  duracao_segundos  INTEGER,
  fonte_id          INTEGER REFERENCES fontes(id),
  PRIMARY KEY (id_projeto, disco_num, posicao)
);

-- Notas e popularidade, só quando efetivamente consultadas
CREATE TABLE IF NOT EXISTS notas (
  id_projeto       TEXT NOT NULL REFERENCES discos(id_projeto),
  plataforma       TEXT NOT NULL,   -- 'RYM','AOTY','Last.fm','ListenBrainz','MusicBrainz'
  tipo             TEXT NOT NULL CHECK (tipo IN ('critica','publico','popularidade')),
  valor            REAL,
  escala           TEXT,            -- '0-5', '0-100', 'ouvintes'...
  num_avaliacoes   INTEGER,
  modo             TEXT NOT NULL CHECK (modo IN ('manual','api')),
  consultado_em    TEXT NOT NULL,
  PRIMARY KEY (id_projeto, plataforma, tipo)
);

-- Links verificados
CREATE TABLE IF NOT EXISTS links (
  id_projeto       TEXT NOT NULL REFERENCES discos(id_projeto),
  plataforma       TEXT NOT NULL CHECK (plataforma IN ('apple_music','qobuz','tidal','bandcamp')),
  url              TEXT NOT NULL,
  regiao           TEXT NOT NULL DEFAULT 'BR',
  verificado_em    TEXT NOT NULL,
  agente           TEXT NOT NULL,
  PRIMARY KEY (id_projeto, plataforma, regiao)
);

-- Afirmações do texto editorial, cada uma com fonte (spec, Módulo 7)
CREATE TABLE IF NOT EXISTS afirmacoes (
  id               INTEGER PRIMARY KEY,
  id_projeto       TEXT NOT NULL REFERENCES discos(id_projeto),
  texto            TEXT NOT NULL,
  tipo             TEXT NOT NULL CHECK (tipo IN ('fato','juizo')),
  atribuido_a      TEXT,            -- obrigatório quando tipo = 'juizo'
  fonte_id         INTEGER NOT NULL REFERENCES fontes(id),
  CHECK (tipo = 'fato' OR atribuido_a IS NOT NULL)
);

-- Correções de registros já publicados
CREATE TABLE IF NOT EXISTS correcoes (
  id               INTEGER PRIMARY KEY,
  id_projeto       TEXT NOT NULL REFERENCES discos(id_projeto),
  data             TEXT NOT NULL DEFAULT (date('now')),
  campo            TEXT NOT NULL,
  valor_antigo     TEXT,
  valor_novo       TEXT,
  motivo           TEXT NOT NULL,
  fonte_id         INTEGER REFERENCES fontes(id),
  agente           TEXT NOT NULL
);

-- Confiabilidade medida das fontes (spec, 3.6)
CREATE TABLE IF NOT EXISTS discordancias_fonte (
  id                   INTEGER PRIMARY KEY,
  id_projeto           TEXT NOT NULL REFERENCES discos(id_projeto),
  fonte_desmentida     TEXT NOT NULL,   -- nome genérico: 'Wikipedia','Discogs','AOTY'...
  fonte_que_desmentiu  TEXT NOT NULL,
  tipo_erro            TEXT NOT NULL CHECK (tipo_erro IN ('dia','mes','ano','pais','placeholder','tipo','outro')),
  decada               INTEGER NOT NULL,
  registrado_em        TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Teto documental e cobertura por dia e ano (spec, 1.3 e 4.2)
CREATE TABLE IF NOT EXISTS cobertura (
  dia_mes              TEXT NOT NULL,   -- MM-DD
  ano                  INTEGER NOT NULL,
  candidatos           INTEGER NOT NULL DEFAULT 0,
  precisao_dia         INTEGER NOT NULL DEFAULT 0,
  precisao_semana      INTEGER NOT NULL DEFAULT 0,
  precisao_mes         INTEGER NOT NULL DEFAULT 0,
  precisao_ano         INTEGER NOT NULL DEFAULT 0,
  confirmados_a        INTEGER NOT NULL DEFAULT 0,
  confirmados_b        INTEGER NOT NULL DEFAULT 0,
  pendentes_c          INTEGER NOT NULL DEFAULT 0,
  excluidos_d          INTEGER NOT NULL DEFAULT 0,
  medido_em            TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (dia_mes, ano)
);

-- Edições publicadas
CREATE TABLE IF NOT EXISTS edicoes (
  data_edicao      TEXT PRIMARY KEY,   -- AAAA-MM-DD
  status           TEXT NOT NULL CHECK (status IN ('COMPLETA','PARCIAL')),
  motivo_parcial   TEXT,
  versao_spec      TEXT NOT NULL,
  gerada_em        TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS edicao_discos (
  data_edicao      TEXT NOT NULL REFERENCES edicoes(data_edicao),
  id_projeto       TEXT NOT NULL REFERENCES discos(id_projeto),
  secao            TEXT NOT NULL CHECK (secao IN ('principal','historicos','semanais',
                                                  'nascidos_29_fev','pendencias')),
  PRIMARY KEY (data_edicao, id_projeto, secao)
);

-- Vista de exportação CSV (spec, Apêndice B)
CREATE VIEW IF NOT EXISTS v_exportacao AS
SELECT d.*,
  (SELECT group_concat(coalesce(f.url, f.nome_fonte) || '|' || coalesce(f.classe,'?') || '|' ||
          coalesce(f.genealogia,'?') || '|' || f.consultado_em, ' ; ')
     FROM fontes f WHERE f.id_projeto = d.id_projeto AND f.campo = 'data' AND f.sucesso = 1) AS fontes_data,
  (SELECT url FROM links l WHERE l.id_projeto = d.id_projeto AND l.plataforma = 'apple_music') AS link_apple_br,
  (SELECT url FROM links l WHERE l.id_projeto = d.id_projeto AND l.plataforma = 'qobuz')       AS link_qobuz_br,
  (SELECT url FROM links l WHERE l.id_projeto = d.id_projeto AND l.plataforma = 'tidal')       AS link_tidal_br,
  (SELECT url FROM links l WHERE l.id_projeto = d.id_projeto AND l.plataforma = 'bandcamp')    AS link_bandcamp
FROM discos d;
