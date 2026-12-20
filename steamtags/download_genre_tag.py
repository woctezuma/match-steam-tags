import logging
from typing import Any

from steamtags.steamspy import download_appdetails, download_top100
from steamtags.utils import (
    get_file_name_for_list_of_genres,
    get_file_name_for_list_of_tags,
    log_progress,
    throttle,
)

logger = logging.getLogger(__name__)


def find_corresponding_genres_and_tags(app_ids: dict[str, Any] | list[str]) -> tuple[list[str], list[str]]:
    genres = set()
    tags = set()

    for counter, app_id in enumerate(app_ids):
        data_app_id = download_appdetails(appid=app_id)

        current_genres = {s.strip() for s in data_app_id.get("genre", "").split(",") if s.strip()}
        current_tags = set(data_app_id.get("tags", {}).keys())

        genres.update(current_genres)
        tags.update(current_tags)

        log_progress(counter, len(app_ids))
        throttle(counter)

    genres = sorted(genres)
    tags = sorted(tags)

    return genres, tags


def download_genre_and_tag_keys(data_source: str = "top100in2weeks") -> tuple[list[str], list[str]]:
    logger.info("Downloading lists of genres and tags for %s.", data_source)

    data = download_top100(request=data_source)

    genres, tags = find_corresponding_genres_and_tags(app_ids=data)

    with open(get_file_name_for_list_of_genres(), "w", encoding="utf8") as f:
        print("\n".join(genres), file=f)

    with open(get_file_name_for_list_of_tags(), "w", encoding="utf8") as f:
        print("\n".join(tags), file=f)

    return genres, tags


if __name__ == "__main__":
    genres, tags = download_genre_and_tag_keys(data_source="top100in2weeks")
