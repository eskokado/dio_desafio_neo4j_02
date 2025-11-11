from neo4j import GraphDatabase
from loguru import logger
from .config import settings


class Neo4jClient:
    """Cliente Neo4j com gestão de sessão e utilitários de escrita/leitura.

    Uso:
        with Neo4jClient() as db:
            db.run("MATCH (n) RETURN count(n)")
    """

    def __init__(self):
        self._driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD),
        )

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def close(self):
        if self._driver:
            self._driver.close()

    def run(self, cypher: str, params: dict | None = None):
        logger.debug(f"Executando Cypher: {cypher[:120]}... params={params}")
        with self._driver.session() as session:
            return session.run(cypher, params or {})

    def write(self, cypher: str, params: dict | None = None):
        with self._driver.session() as session:
            return session.execute_write(lambda tx: tx.run(cypher, params or {}))

    def read(self, cypher: str, params: dict | None = None):
        with self._driver.session() as session:
            return session.execute_read(lambda tx: tx.run(cypher, params or {}))


def ensure_constraints(db: Neo4jClient):
    """Cria índices/constraints essenciais.

    Idempotente: usa IF NOT EXISTS.
    """
    statements = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (a:Artist) REQUIRE a.name IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (t:Recording) REQUIRE t.track_id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (g:Genre) REQUIRE g.name IS UNIQUE",
    ]
    for stmt in statements:
        db.run(stmt)
        logger.info(f"Constraint aplicada: {stmt}")