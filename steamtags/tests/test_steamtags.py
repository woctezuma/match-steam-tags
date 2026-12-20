import os
import time
from unittest import mock

import pytest

import steamtags
from steamtags.steamspy import download_top100
from steamtags.utils import (
    get_file_name_for_clustering_of_app_ids_by_genre,
    get_file_name_for_list_of_genres,
    is_obsolete,
)

TOP100 = {
    "730": {"name": "Counter-Strike 2"},
    "440": {"name": "Team Fortress 2"},
    "999": {"name": "Missing details"},
}

APPDETAILS = {
    "730": {"genre": "Action, Shooter", "tags": {"Action": 100, "Shooter": 90}},
    "440": {"genre": "Action", "tags": {"Action": 100, "Free to Play": 80}},
    "999": {},
}

CLUSTER = {"730": {}, "440": {}}

EXPECTED_GENRES_DICT = {"Action": [730, 440], "Shooter": [730, 440]}
EXPECTED_TAGS_DICT = {
    "Action": [730, 440],
    "Free to Play": [730, 440],
    "Shooter": [730, 440],
}


def fake_steamspy_download(data_request):
    request = data_request["request"]

    if request in {"top100in2weeks", "top100forever", "top100owned"}:
        return TOP100
    if request == "appdetails":
        return APPDETAILS[str(data_request["appid"])]
    if request == "genre":
        return CLUSTER
    if request == "tag":
        return CLUSTER

    raise ValueError(f"Unexpected request: {request}")


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("STEAMTAGS_DATA_DIR", str(tmp_path))
    return tmp_path


@pytest.fixture
def steamspy_mock(data_dir):
    with mock.patch("steamspypi.download", side_effect=fake_steamspy_download) as download_mock:
        yield download_mock


@pytest.mark.parametrize("data_source", ["top100in2weeks", "top100forever", "top100owned"])
def test_download(data_source, steamspy_mock):
    genres_dict, tags_dict = steamtags.download(data_source)

    assert genres_dict == EXPECTED_GENRES_DICT
    assert tags_dict == EXPECTED_TAGS_DICT


def test_download_default(steamspy_mock):
    genres_dict, tags_dict = steamtags.download()

    assert len(genres_dict) > 0
    assert len(tags_dict) > 0


def test_load_uses_cache_on_second_call(steamspy_mock):
    first_genres, first_tags = steamtags.load()
    call_count = steamspy_mock.call_count

    second_genres, second_tags = steamtags.load()

    assert (first_genres, first_tags) == (second_genres, second_tags)
    assert steamspy_mock.call_count == call_count


def test_load_redownloads_when_cache_is_from_a_previous_day(data_dir, steamspy_mock):
    steamtags.load()

    cache_files = list(data_dir.glob("*.json"))
    assert cache_files

    stale_timestamp = time.time() - 2 * 24 * 60 * 60
    for cache_file in cache_files:
        os.utime(cache_file, (stale_timestamp, stale_timestamp))

    genres_dict, tags_dict = steamtags.load()

    assert genres_dict == EXPECTED_GENRES_DICT
    assert tags_dict == EXPECTED_TAGS_DICT
    assert not is_obsolete(get_file_name_for_list_of_genres())
    assert not is_obsolete(get_file_name_for_clustering_of_app_ids_by_genre())


def test_is_obsolete(data_dir):
    fresh_file = data_dir / "fresh.json"
    fresh_file.touch()
    assert not is_obsolete(fresh_file)

    stale_file = data_dir / "stale.json"
    stale_file.touch()
    stale_timestamp = time.time() - 2 * 24 * 60 * 60
    os.utime(stale_file, (stale_timestamp, stale_timestamp))
    assert is_obsolete(stale_file)

    assert is_obsolete(data_dir / "missing.json")


def test_retries_failed_requests():
    side_effects = [Exception("boom"), CLUSTER]
    with mock.patch("steamspypi.download", side_effect=side_effects), mock.patch("time.sleep"):
        data = download_top100("top100in2weeks")

    assert data == CLUSTER
