import json

from steamtags.download_genre import populate_genres
from steamtags.download_genre_tag import download_genre_and_tag_keys
from steamtags.utils import (
    get_file_name_for_clustering_of_app_ids_by_genre,
    get_file_name_for_list_of_genres,
    is_obsolete,
)


def parse_genre_keys() -> list[str]:
    with open(get_file_name_for_list_of_genres(), encoding="utf8") as f:
        genres = [line.strip() for line in f.readlines()]

    return genres


def load_genre_keys() -> list[str]:
    if is_obsolete(get_file_name_for_list_of_genres()):
        genres, _ = download_genre_and_tag_keys()
    else:
        genres = parse_genre_keys()

    return genres


def load_genre_values() -> dict[str, list[int]]:
    fname = get_file_name_for_clustering_of_app_ids_by_genre()

    if is_obsolete(fname):
        genres = load_genre_keys()
        genres_dict = populate_genres(genres)
    else:
        with open(fname, encoding="utf8") as f:
            genres_dict = json.load(f)

    return genres_dict


if __name__ == "__main__":
    genres_dict = load_genre_values()
