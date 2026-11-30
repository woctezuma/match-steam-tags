import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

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


class TestSteamTagsMethods(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        env_patcher = mock.patch.dict(os.environ, {"STEAMTAGS_DATA_DIR": self.temp_dir.name})
        env_patcher.start()
        self.addCleanup(env_patcher.stop)

        steamspy_patcher = mock.patch("steamspypi.download", side_effect=fake_steamspy_download)
        self.steamspy_mock = steamspy_patcher.start()
        self.addCleanup(steamspy_patcher.stop)

    def check_download(self, data_source):
        genres_dict, tags_dict = steamtags.download(data_source)

        assert genres_dict == EXPECTED_GENRES_DICT
        assert tags_dict == EXPECTED_TAGS_DICT

    def test_download_top100in2weeks(self):
        self.check_download("top100in2weeks")

    def test_download_top100forever(self):
        self.check_download("top100forever")

    def test_download_top100owned(self):
        self.check_download("top100owned")

    def test_download_default(self):
        genres_dict, tags_dict = steamtags.download()

        assert len(genres_dict) > 0
        assert len(tags_dict) > 0

    def test_load_uses_cache_on_second_call(self):
        first_genres, first_tags = steamtags.load()
        call_count = self.steamspy_mock.call_count

        second_genres, second_tags = steamtags.load()

        assert (first_genres, first_tags) == (second_genres, second_tags)
        assert self.steamspy_mock.call_count == call_count

    def test_load_redownloads_when_cache_is_from_a_previous_day(self):
        steamtags.load()

        stale_timestamp = time.time() - 2 * 24 * 60 * 60
        for cache_file in Path(self.temp_dir.name).glob("*.json"):
            os.utime(cache_file, (stale_timestamp, stale_timestamp))

        genres_dict, tags_dict = steamtags.load()

        assert genres_dict == EXPECTED_GENRES_DICT
        assert tags_dict == EXPECTED_TAGS_DICT
        assert not is_obsolete(get_file_name_for_list_of_genres())
        assert not is_obsolete(get_file_name_for_clustering_of_app_ids_by_genre())

    def test_is_obsolete(self):
        fresh_file = Path(self.temp_dir.name) / "fresh.json"
        fresh_file.touch()
        assert not is_obsolete(fresh_file)

        stale_file = Path(self.temp_dir.name) / "stale.json"
        stale_file.touch()
        stale_timestamp = time.time() - 2 * 24 * 60 * 60
        os.utime(stale_file, (stale_timestamp, stale_timestamp))
        assert is_obsolete(stale_file)

        assert is_obsolete(Path(self.temp_dir.name) / "missing.json")

    def test_retries_failed_requests(self):
        side_effects = [Exception("boom"), CLUSTER]
        with mock.patch("steamspypi.download", side_effect=side_effects):
            with mock.patch("time.sleep"):
                data = download_top100("top100in2weeks")

        assert data == CLUSTER


if __name__ == "__main__":
    unittest.main()
