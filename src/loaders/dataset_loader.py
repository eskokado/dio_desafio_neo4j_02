import os
import random
import pandas as pd
from loguru import logger
from ..config import settings


# Pré-geração de usuários fictícios (apenas se habilitado em TESTE)
_FAKE_USERS: list[str] = []
if settings.FAKE_USERS_ENABLED:
    count = max(0, settings.FAKE_USERS_COUNT)
    _FAKE_USERS = [f"user_{i:06d}" for i in range(1, count + 1)]
    logger.info(f"[FAKE] Usuários fictícios pré-gerados: {len(_FAKE_USERS)}")


def iter_rows(limit: int | None = None):
    """Itera linhas do CSV respeitando chunksize e limite.

    Retorna dicionários normalizados pelas colunas definidas em settings.
    """
    csv_path = settings.DATASET_CSV_PATH
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Arquivo CSV não encontrado: {csv_path}")

    chunksize = settings.CSV_CHUNKSIZE
    used = 0
    logger.info(f"Lendo CSV: {csv_path} (chunksize={chunksize}, limite={limit})")
    for chunk in pd.read_csv(
        csv_path,
        delimiter=settings.CSV_DELIMITER,
        encoding=settings.CSV_ENCODING,
        chunksize=chunksize,
        on_bad_lines='skip',
    ):
        for _, row in chunk.iterrows():
            rec = {
                'track_id': row.get(settings.COL_TRACK_ID),
                'track_name': row.get(settings.COL_TRACK_NAME),
                'artist_name': row.get(settings.COL_ARTIST_NAME),
                'genre': row.get(settings.COL_GENRE),
                'user_id': row.get(settings.COL_USER_ID),
                'play_count': row.get(settings.COL_PLAY_COUNT, 1) or 1,
            }

            # Validação mínima
            if not rec['artist_name'] or not rec['track_id']:
                continue

            # 1) Linha original para criar metadados (Artist/Recording/Genre)
            yield rec

            # 2) Geração de interações fictícias (apenas em TESTE quando habilitado)
            if settings.FAKE_USERS_ENABLED and _FAKE_USERS:
                k_min = max(0, settings.FAKE_LISTENS_PER_TRACK_MIN)
                k_max = max(k_min, settings.FAKE_LISTENS_PER_TRACK_MAX)
                k = random.randint(k_min, k_max)
                if k > 0:
                    # amostra de usuários únicos para esta faixa
                    sample_size = min(k, len(_FAKE_USERS))
                    chosen = random.sample(_FAKE_USERS, sample_size)
                    for uid in chosen:
                        fake_play = random.randint(settings.FAKE_PLAYCOUNT_MIN, settings.FAKE_PLAYCOUNT_MAX)
                        yield {
                            'track_id': rec['track_id'],
                            'track_name': rec['track_name'],
                            'artist_name': rec['artist_name'],
                            'genre': rec['genre'],
                            'user_id': uid,
                            'play_count': fake_play,
                        }
            used += 1
            if limit and used >= limit:
                return