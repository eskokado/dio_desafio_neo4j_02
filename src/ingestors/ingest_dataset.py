from loguru import logger
from ..neo4j_client import Neo4jClient, ensure_constraints
from ..loaders.dataset_loader import iter_rows
from ..config import settings


def upsert_artist(db: Neo4jClient, name: str):
    db.write(
        """
        MERGE (a:Artist {name:$name})
        ON CREATE SET a.created_at = timestamp()
        RETURN a
        """,
        {"name": name},
    )


def upsert_genre(db: Neo4jClient, name: str | None):
    if not name:
        return
    db.write(
        """
        MERGE (g:Genre {name:$name})
        ON CREATE SET g.created_at = timestamp()
        RETURN g
        """,
        {"name": name},
    )


def upsert_recording(db: Neo4jClient, track_id: str, title: str | None, artist_name: str):
    db.write(
        """
        MERGE (t:Recording {track_id:$track_id})
        ON CREATE SET t.title = coalesce($title, $track_id), t.created_at = timestamp()
        WITH t
        MATCH (a:Artist {name:$artist_name})
        MERGE (t)-[:BY]->(a)
        RETURN t
        """,
        {"track_id": track_id, "title": title, "artist_name": artist_name},
    )


def link_genre_to_artist(db: Neo4jClient, artist_name: str, genre_name: str | None):
    if not genre_name:
        return
    db.write(
        """
        MATCH (a:Artist {name:$artist_name})
        MERGE (g:Genre {name:$genre_name})
        MERGE (a)-[:IN_GENRE]->(g)
        """,
        {"artist_name": artist_name, "genre_name": genre_name},
    )


def upsert_interaction(db: Neo4jClient, user_id: str | None, track_id: str, play_count: int):
    """Cria aresta LISTENED_TO quando user_id disponível.

    Caso não exista user_id, não cria interação de usuário (MVP sem personalização),
    mas ainda assim teremos nós e relacionamentos de metadados para consultas globais.
    """
    if not user_id:
        return
    db.write(
        """
        MERGE (u:User {id:$user_id})
        MERGE (t:Recording {track_id:$track_id})
        MERGE (u)-[l:LISTENED_TO]->(t)
        ON CREATE SET l.play_count = $play_count, l.last_play_at = datetime()
        ON MATCH SET l.play_count = coalesce(l.play_count,0) + $play_count, l.last_play_at = datetime()
        """,
        {"user_id": user_id, "track_id": track_id, "play_count": int(play_count)},
    )


def run_ingestion():
    """Executa a ingestão limitada pelo IMPORT_LIMIT.

    Passos:
    - Cria constraints
    - Itera o dataset, upsert Artist/Genre/Recording
    - Cria LISTENED_TO quando houver user_id
    """
    logger.info("Iniciando ingestão do dataset MSD/Kaggle")
    with Neo4jClient() as db:
        ensure_constraints(db)

        count = 0
        for rec in iter_rows(limit=settings.IMPORT_LIMIT):
            artist = str(rec['artist_name']).strip()
            track_id = str(rec['track_id']).strip()
            title = (str(rec['track_name']).strip() if rec['track_name'] else None)
            genre = (str(rec['genre']).strip() if rec['genre'] else None)
            user_id = (str(rec['user_id']).strip() if rec['user_id'] else None)
            play_count = int(rec['play_count'] or 1)

            upsert_artist(db, artist)
            upsert_genre(db, genre)
            link_genre_to_artist(db, artist, genre)
            upsert_recording(db, track_id, title, artist)
            upsert_interaction(db, user_id, track_id, play_count)

            count += 1
            if count % 500 == 0:
                logger.info(f"Processados {count} registros...")

        logger.success(f"Ingestão concluída. Registros processados: {count}")


if __name__ == "__main__":
    run_ingestion()