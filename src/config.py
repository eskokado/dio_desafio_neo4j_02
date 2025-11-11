from dotenv import load_dotenv
import os

def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}

load_dotenv()


class Settings:
    """Carrega configurações do ambiente.

    Mantém todas as variáveis centralizadas e com defaults seguros.
    """

    APP_ENV: str = os.getenv("APP_ENV", "dev")

    # Neo4j
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USERNAME: str = os.getenv("NEO4J_USERNAME", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "")

    # Dataset (CSV direto)
    DATASET_CSV_PATH: str = os.getenv("DATASET_CSV_PATH", "./dados/Music Info.csv")
    CSV_DELIMITER: str = os.getenv("CSV_DELIMITER", ",")
    CSV_ENCODING: str = os.getenv("CSV_ENCODING", "utf-8")
    CSV_CHUNKSIZE: int = int(os.getenv("CSV_CHUNKSIZE", "1000"))
    IMPORT_LIMIT: int = int(os.getenv("IMPORT_LIMIT", "5000"))

    # Mapeamento de colunas
    COL_TRACK_ID: str = os.getenv("CSV_COLUMNS_TRACK_ID", "track_id")
    COL_TRACK_NAME: str = os.getenv("CSV_COLUMNS_TRACK_NAME", "track_name")
    COL_ARTIST_NAME: str = os.getenv("CSV_COLUMNS_ARTIST_NAME", "artist_name")
    COL_GENRE: str = os.getenv("CSV_COLUMNS_GENRE", "genre")
    COL_USER_ID: str = os.getenv("CSV_COLUMNS_USER_ID", "user_id")
    COL_PLAY_COUNT: str = os.getenv("CSV_COLUMNS_PLAY_COUNT", "play_count")

    # Dados fictícios (apenas TESTE)
    FAKE_USERS_ENABLED: bool = _parse_bool(os.getenv("FAKE_USERS_ENABLED"), False)
    FAKE_USERS_COUNT: int = int(os.getenv("FAKE_USERS_COUNT", "1000"))
    FAKE_LISTENS_PER_TRACK_MIN: int = int(os.getenv("FAKE_LISTENS_PER_TRACK_MIN", "0"))
    FAKE_LISTENS_PER_TRACK_MAX: int = int(os.getenv("FAKE_LISTENS_PER_TRACK_MAX", "3"))
    FAKE_PLAYCOUNT_MIN: int = int(os.getenv("FAKE_PLAYCOUNT_MIN", "1"))
    FAKE_PLAYCOUNT_MAX: int = int(os.getenv("FAKE_PLAYCOUNT_MAX", "5"))


settings = Settings()

# Enforce: dados fictícios apenas em ambiente de teste
if settings.APP_ENV != "test":
    settings.FAKE_USERS_ENABLED = False