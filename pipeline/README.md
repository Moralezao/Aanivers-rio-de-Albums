# Preparação e importação Codex — 3.1.0 (parcial)

Código incorporado da execução anterior, sem apagar os originais. Não é a implementação completa da tarefa 0001. A autoridade é `../spec/ESPECIFICACAO.md`; a versão Codex é apenas proposta em `../spec/propostas/2026-12-01-v3-codex.md`.

## Estado e limites

`catalogo.py` importa MusicBrainz **release-group JSON** e Discogs masters/releases XML em SQLite, exigindo SHA-256 correto. Mantém descobertas separadas de confirmações e não promove A/B. Esse SQLite NÃO substitui `dados/projeto.sqlite` criado com `db/schema.sql`, nem a réplica PostgreSQL MusicBrainz exigida pela tarefa 0001. A ingestão Discogs masters foi executada integralmente; MusicBrainz e Discogs releases só foram testados com dados sintéticos.

`preparar.py` contém janela D+7–D+30, observância de 29/02, amostragem e limiares da **proposta Codex**, diferentes da auditoria oficial (>3%). Não usar sua decisão de limiar em produção sem aprovação da proposta.

`baixar.py` contém URLs e checksums dos snapshots antigos (MusicBrainz JSON 28/11/2026 e Discogs 01/12/2026). NÃO é downloader da réplica PostgreSQL da tarefa 0001. Precisa confirmar o snapshot e permitir atualização controlada antes da próxima execução. Retomada só funciona se o servidor aceitar ranges; Discogs releases recusou. `--restart` reinicia o arquivo parcial, por isso exige o OK solicitado pelo usuário. Nenhum download foi executado nesta integração.

`verificar_acessos.py` testa doze URLs de acesso HTTP. Não cobre ainda todos os endpoints da tarefa 0001 e HTTP 200 não comprova conteúdo útil ou permissão de automação. O diretório de evidências deve existir antes da execução. Não executar até o OK.

## Teste local sem rede

```sh
python3 -m unittest discover -s pipeline -v
```

Os testes usam diretórios temporários e dados sintéticos. Não alteram a base importada nem contam como auditoria independente.

## Persistência

A execução anterior está documentada em `auditoria/logs/2026-12-01-codex-fase0.md`. A base continua fora deste checkout. Após OK, pode ser movida para `dados/legado/catalogo-discogs-masters.sqlite3`, mantendo seu esquema distinto do oficial. Dumps e bancos são ignorados pelo Git; não usar `git add -f` para incluí-los.

Antes de concluir 0001: implementar importação PostgreSQL núcleo+derivados, a réplica Discogs, o esquema oficial, cruzamento por identificadores e a consulta de aceitação de 02/12. Executar testes reais de conteúdo após importação, sem classificar A/B.
