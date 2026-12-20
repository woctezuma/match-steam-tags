import json

from steamtags.download_genre_tag import download_genre_and_tag_keys
from steamtags.download_tag import populate_tags
from steamtags.utils import (
    get_file_name_for_clustering_of_app_ids_by_tag,
    get_file_name_for_list_of_tags,
    is_obsolete,
)


def parse_tag_keys() -> list[str]:
    with open(get_file_name_for_list_of_tags(), encoding="utf8") as f:
        tags = [line.strip() for line in f.readlines()]

    return tags


def load_tag_keys() -> list[str]:
    if is_obsolete(get_file_name_for_list_of_tags()):
        _, tags = download_genre_and_tag_keys()
    else:
        tags = parse_tag_keys()

    return tags


def load_tag_values() -> dict[str, list[int]]:
    fname = get_file_name_for_clustering_of_app_ids_by_tag()

    if is_obsolete(fname):
        tags = load_tag_keys()
        tags_dict = populate_tags(tags)
    else:
        with open(fname, encoding="utf8") as f:
            tags_dict = json.load(f)

    return tags_dict


if __name__ == "__main__":
    tags_dict = load_tag_values()
