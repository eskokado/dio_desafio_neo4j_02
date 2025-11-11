from loguru import logger
from src.ingestors.ingest_dataset import run_ingestion
from src.config import settings


def main():
    logger.info("MVP - Iniciando importação Rock/Pop (máx. IMPORT_LIMIT)")
    logger.info(
        f"Ambiente: {settings.APP_ENV} | FAKE_USERS_ENABLED={settings.FAKE_USERS_ENABLED} | "
        f"FAKE_USERS_COUNT={settings.FAKE_USERS_COUNT} | LISTENS_PER_TRACK=[{settings.FAKE_LISTENS_PER_TRACK_MIN},{settings.FAKE_LISTENS_PER_TRACK_MAX}] | "
        f"PLAYCOUNT_RANGE=[{settings.FAKE_PLAYCOUNT_MIN},{settings.FAKE_PLAYCOUNT_MAX}]"
    )
    run_ingestion()


if __name__ == "__main__":
    main()