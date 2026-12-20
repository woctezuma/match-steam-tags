import json
import logging

from steamtags.steamspy import download_tag
from steamtags.utils import (
    get_file_name_for_clustering_of_app_ids_by_tag,
    log_progress,
    throttle,
)

logger = logging.getLogger(__name__)


def populate_tags(tags: list[str]) -> dict[str, list[int]]:
    logger.info("Downloading clusters of appIDs for each tag.")

    tags_dict: dict[str, list[int]] = {}

    for counter, current_tag in enumerate(tags):
        data = download_tag(tag=current_tag)

        tags_dict[current_tag] = [int(app_id) for app_id in data]

        log_progress(counter, len(tags))
        throttle(counter)

    fname = get_file_name_for_clustering_of_app_ids_by_tag()

    with open(fname, "w", encoding="utf8") as f:
        json.dump(tags_dict, f)

    return tags_dict
