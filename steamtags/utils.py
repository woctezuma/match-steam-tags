import logging
import os
import time
from datetime import date
from pathlib import Path

logger = logging.getLogger(__name__)

REQUESTS_PER_SECOND = 4

DATA_FOLDER_ENV_VAR = "STEAMTAGS_DATA_DIR"


def get_data_folder() -> str:
    data_path = os.environ.get(DATA_FOLDER_ENV_VAR, "data/")
    Path(data_path).mkdir(parents=True, exist_ok=True)
    return data_path


def is_obsolete(file_name: str | Path) -> bool:
    file_path = Path(file_name)
    if not file_path.exists():
        return True
    file_date = date.fromtimestamp(file_path.stat().st_mtime)
    return file_date < date.today()


def log_progress(counter: int, total: int) -> None:
    if counter % REQUESTS_PER_SECOND == 0:
        logger.info("%d/%d", counter, total)


def throttle(counter: int) -> None:
    if counter > 0 and counter % REQUESTS_PER_SECOND == 0:
        time.sleep(1)


def get_file_name_for_list_of_genres() -> str:
    return str(Path(get_data_folder()) / "genre_keys.json")


def get_file_name_for_clustering_of_app_ids_by_genre() -> str:
    return str(Path(get_data_folder()) / "genre_values.json")


def get_file_name_for_list_of_tags() -> str:
    return str(Path(get_data_folder()) / "tag_keys.json")


def get_file_name_for_clustering_of_app_ids_by_tag() -> str:
    return str(Path(get_data_folder()) / "tag_values.json")
