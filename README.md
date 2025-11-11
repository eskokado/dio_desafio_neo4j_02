# Sistema de Recomendações por Grafos (Neo4j + Python)

Este projeto monta um grafo com artistas, faixas e gêneros (Rock/Pop no MVP) a partir de um dataset público (MSD/Kaggle) em CSV e executa consultas Cypher para identificar tendências e recomendações.

## Pré-requisitos
- Docker e Docker Compose instalados.
- Neo4j não precisa estar instalado localmente: o Compose sobe um container Neo4j.
 - Arquivo `dados/Music Info.csv` presente (CSV texto direto, sem zip).

## Configuração de ambiente
1. Copie o arquivo `.env.example` para `.env` e preencha:
   - `NEO4J_PASSWORD` (obrigatório para o container Neo4j). O usuário é `neo4j` por padrão.
   - Ajuste o mapeamento das colunas se necessário (confira o cabeçalho do CSV dentro do zip).
   - `IMPORT_LIMIT=5000` (MVP).
   - `DATASET_CSV_PATH=./dados/Music Info.csv`.
2. Não comite o `.env`.

## Subir com Docker Compose
Para subir Neo4j (com APOC) e rodar a ingestão da aplicação:

```bash
docker compose up -d neo4j
# Aguarde ficar saudável (healthcheck).
docker compose run --rm app
```

Obs.: `docker compose run` garante que a ingestão rode após o Neo4j estar saudável. Se preferir rodar tudo junto:

```bash
docker compose up --build
```

## Acesso ao Neo4j Browser
- Abra: http://localhost:7474
- Autentique com usuário `neo4j` e a senha definida em `NEO4J_PASSWORD`.
- Execute o schema:
  - Menu → Open → cole o conteúdo de `cypher/schema.cypher` ou use o Browser para rodar os comandos de constraints.
- Execute consultas de exemplo em `cypher/queries.cypher`.

## Variáveis principais no `.env`
```
APP_ENV=dev
NEO4J_URI=bolt://neo4j:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=<defina>
DATASET_CSV_PATH=./dados/Music Info.csv
CSV_DELIMITER=,
CSV_ENCODING=utf-8
CSV_CHUNKSIZE=1000
IMPORT_LIMIT=5000
CSV_COLUMNS_TRACK_ID=track_id
CSV_COLUMNS_TRACK_NAME=track_name
CSV_COLUMNS_ARTIST_NAME=artist_name
CSV_COLUMNS_GENRE=genre
CSV_COLUMNS_USER_ID=user_id
CSV_COLUMNS_PLAY_COUNT=play_count

# (Somente TESTES) Usuários fictícios
FAKE_USERS_ENABLED=false
FAKE_USERS_COUNT=1000
FAKE_LISTENS_PER_TRACK_MIN=0
FAKE_LISTENS_PER_TRACK_MAX=3
FAKE_PLAYCOUNT_MIN=1
FAKE_PLAYCOUNT_MAX=5
```

## Comandos úteis
- Rebuild da imagem da aplicação:
  ```bash
  docker compose build app
  ```
- Rodar ingestão novamente:
  ```bash
  docker compose run --rm app
  ```
- Derrubar serviços:
  ```bash
  docker compose down -v
  ```

## Notas de segurança
- Senhas, tokens e segredos devem ficar somente no `.env`.
- `.dockerignore` evita incluir o `.env` e a pasta `dados/` na imagem.
 - Importante: o container Neo4j usa a variável `NEO4J_AUTH` no formato `neo4j/<SENHA>`. O Compose já está configurado com `NEO4J_AUTH=neo4j/${NEO4J_PASSWORD}`; evite usar `:` na senha e não inclua `/`, pois esse caractere é utilizado como separador.

## Dados fictícios (somente TESTES)
Para simular interações de usuários quando o CSV não possui `user_id`, o loader pode gerar usuários e escutas aleatórias. Por segurança, isso só funciona em `APP_ENV=test`.

Passos:
1. No `.env`, ajuste:
   - `APP_ENV=test`
   - `FAKE_USERS_ENABLED=true`
   - (Opcional) `FAKE_USERS_COUNT`, `FAKE_LISTENS_PER_TRACK_MIN/MAX`, `FAKE_PLAYCOUNT_MIN/MAX`.
2. Suba e rode:
   ```bash
   docker compose up -d neo4j
   docker compose run --rm app
   ```
3. Valide no Browser:
   ```cypher
   MATCH (u:User) RETURN count(u) AS users;
   MATCH ()-[r:LISTENED_TO]->() RETURN count(r) AS rel_LISTENED_TO;
   MATCH (u:User)-[l:LISTENED_TO]->(t:Recording)-[:BY]->(a:Artist)
   RETURN u.id AS user, t.track_id AS track_id, a.name AS artist, l.play_count AS plays LIMIT 10;
   ```

Avisos:
- Nunca habilitar dados fictícios em `dev` ou `prod`.
- Fora de `APP_ENV=test`, o sistema desabilita automaticamente `FAKE_USERS_ENABLED`.

## Estrutura do projeto
```
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── cypher/
│   ├── schema.cypher
│   └── queries.cypher
├── dados/
│   └── Music Info.csv
├── requirements.txt
└── src/
    ├── config.py
    ├── neo4j_client.py
    ├── loaders/dataset_loader.py
    ├── ingestors/ingest_dataset.py
    └── main.py
```

## Fluxo de ingestão (MVP)
1. Leitura do CSV diretamente do disco (por chunks).
2. Criação de nós: `Artist`, `Recording`, `Genre` e relacionamentos `BY` e `IN_GENRE`.
3. Criação de aresta `LISTENED_TO` apenas quando houver `user_id` no dataset.
4. Limite de registros controlado por `IMPORT_LIMIT`.

## Consultas Cypher incluídas
- Top artistas Rock/Pop.
- Recomendação simples por popularidade (evita já ouvidos se houver usuário).
- Similaridade de usuários por Jaccard (requer APOC).
- Artistas emergentes em 30 dias.

## Como usar parâmetros no Neo4j Browser
Algumas consultas usam variáveis (por exemplo, `$userId`). No Browser, defina os parâmetros antes de executar:

- Definir um parâmetro:
  ```
  :param userId => "user_000003"
  ```
- Executar a consulta parametrizada:
  ```cypher
  MATCH (u:User {id:$userId})-[:LISTENED_TO]->(:Recording)-[:BY]->(a:Artist)
  RETURN a.name LIMIT 20;
  ```
- Definir vários de uma vez:
  ```
  :params { userId: "user_000003", top:20 }
  ```
- Listar/remover parâmetros:
  ```
  :params
  :param userId => null
  ```

Alternativa sem parâmetros: use valores literais diretamente na query.
```cypher
MATCH (u:User {id:1})-[:LISTENED_TO]->(:Recording)-[:BY]->(a:Artist)
RETURN a.name LIMIT 20;
```

Encontrar um usuário fictício para testar:
```cypher
MATCH (u:User) WHERE u.id STARTS WITH 'user_' RETURN u.id LIMIT 10;
// ou aleatório
MATCH (u:User) RETURN u.id ORDER BY rand() LIMIT 1;
```

## Próximos passos
- Validar o mapeamento das colunas do CSV e ajustar `.env`.
- Rodar ingestão e consultar no Browser.
- Integrar posteriormente metadados do MusicBrainz e datasets com interações mais ricas para recomendações personalizadas.

---
Breve relatório: A solução foi estruturada em módulos pequenos, com variáveis em `.env`, Dockerfile e Compose para execução local isolada. Neo4j sobe com APOC e healthcheck; a aplicação lê o dataset zipado por chunks e cria o grafo. Recomendo validar o cabeçalho do CSV, usar `docker compose run --rm app` (após `neo4j` saudável) e, na evolução, integrar dados de interação com maior densidade para melhorar recomendações por usuário e explorar GDS para métricas de similaridade e centralidade.