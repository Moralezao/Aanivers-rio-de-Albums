-- Fatia do dia a partir de uma réplica PostgreSQL do MusicBrainz.
-- Parâmetros: :mes, :dia (ex.: 12, 2)
-- Não executada ainda: o MusicBrainz é inacessível no ambiente do Claude.
-- Codex: ajustar ao ambiente, executar e registrar o resultado em auditoria/logs/.
--
-- Lógica (spec, Módulo 2):
--  1. Para cada release group de álbum e cada país, pega a PRIMEIRA data com dia
--     completo entre as edições oficiais daquele país.
--  2. Mantém só os pares (álbum, país) cuja primeira data cai no dia pedido.
--  3. Sinaliza quando existe edição no mesmo país com ano anterior mas sem dia
--     (possível edição anterior de data incompleta -> item de fila).
--  4. Exclui coletâneas, demos, remixes e DJ-mixes; mantém os demais tipos
--     secundários para classificação (Live, Soundtrack, Mixtape/Street...).
--  5. A comparação com o país do artista é feita depois, em Python
--     (artist.area -> país via hierarquia de áreas).

WITH oficiais AS (
  SELECT r.id AS release_id, r.release_group
  FROM release r
  JOIN release_status rs ON rs.id = r.status AND rs.name = 'Official'
),
datas_pais AS (
  SELECT o.release_group,
         rc.country AS area_pais,
         MIN(make_date(rc.date_year, rc.date_month, rc.date_day))
           FILTER (WHERE rc.date_month IS NOT NULL AND rc.date_day IS NOT NULL) AS primeira_data_dia,
         MIN(rc.date_year) AS menor_ano_qualquer_precisao
  FROM oficiais o
  JOIN release_country rc ON rc.release = o.release_id
  WHERE rc.date_year IS NOT NULL
  GROUP BY o.release_group, rc.country
),
excluidos AS (
  SELECT j.release_group
  FROM release_group_secondary_type_join j
  JOIN release_group_secondary_type st ON st.id = j.secondary_type
  WHERE st.name IN ('Compilation', 'Demo', 'Remix', 'DJ-mix')
)
SELECT
  rg.gid                                   AS mbid_release_group,
  rg.name                                  AS titulo,
  ac.name                                  AS artista_credito,
  iso.code                                 AS pais_lancamento,
  dp.primeira_data_dia                     AS data_lancamento,
  (dp.menor_ano_qualquer_precisao < EXTRACT(YEAR FROM dp.primeira_data_dia))
                                           AS possivel_edicao_anterior_incompleta,
  (SELECT string_agg(st.name, ',')
     FROM release_group_secondary_type_join j
     JOIN release_group_secondary_type st ON st.id = j.secondary_type
    WHERE j.release_group = rg.id)         AS tipos_secundarios,
  (SELECT string_agg(a.gid::text, ',')
     FROM artist_credit_name acn JOIN artist a ON a.id = acn.artist
    WHERE acn.artist_credit = ac.id)       AS mbid_artistas
FROM release_group rg
JOIN release_group_primary_type pt ON pt.id = rg.type AND pt.name = 'Album'
JOIN artist_credit ac              ON ac.id = rg.artist_credit
JOIN datas_pais dp                 ON dp.release_group = rg.id
JOIN iso_3166_1 iso                ON iso.area = dp.area_pais
WHERE dp.primeira_data_dia IS NOT NULL
  AND EXTRACT(MONTH FROM dp.primeira_data_dia) = :mes
  AND EXTRACT(DAY   FROM dp.primeira_data_dia) = :dia
  AND EXTRACT(YEAR  FROM dp.primeira_data_dia) BETWEEN 1960 AND 2019
  AND rg.id NOT IN (SELECT release_group FROM excluidos)
ORDER BY data_lancamento, artista_credito;

-- Atenção:
--  * Lançamentos "Worldwide" (XW) e "Europe" (XE) aparecem com esses códigos;
--    tratar como item de fila (pais_ambiguo), não como país do artista.
--  * Para a medição de viabilidade (tarefa 0002), rodar também uma versão sem o
--    filtro de dia, agrupando por precisão (dia, mês, só ano) e por ano.
