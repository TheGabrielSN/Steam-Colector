import json
import unittest
from unittest.mock import patch
from urllib.error import URLError
from urllib.parse import parse_qs, urlparse

from steam_collector.domain.exceptions import SteamAPIError
from steam_collector.infrastructure.settings import SteamAPISettings
from steam_collector.infrastructure.steam_web_api import SteamWebAPIClient


class FakeHTTPResponse:
    def __init__(self, payload: dict) -> None:
        self._payload = payload

    def read(self) -> bytes:
        return json.dumps(self._payload).encode("utf-8")

    def __enter__(self) -> "FakeHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class SteamWebAPIClientTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = SteamAPISettings(api_key="secret-key")
        self.client = SteamWebAPIClient(settings=self.settings)

    def test_get_player_summary_returns_profile(self) -> None:
        payload = {
            "response": {
                "players": [
                    {
                        "steamid": "76561197960434622",
                        "personaname": "Robin",
                        "profileurl": "https://steamcommunity.com/profiles/76561197960434622/",
                        "avatarfull": "https://cdn.example/avatar.jpg",
                        "communityvisibilitystate": 3,
                        "profilestate": 1,
                    }
                ]
            }
        }

        with patch(
            "steam_collector.infrastructure.steam_web_api.urlopen",
            return_value=FakeHTTPResponse(payload),
        ) as mocked_urlopen:
            profile = self.client.get_player_summary("76561197960434622")

        self.assertEqual(profile.steam_id, "76561197960434622")
        self.assertEqual(profile.persona_name, "Robin")

        request = mocked_urlopen.call_args.args[0]
        parsed_url = urlparse(request.full_url)
        query = parse_qs(parsed_url.query)

        self.assertEqual(parsed_url.path, "/ISteamUser/GetPlayerSummaries/v2/")
        self.assertEqual(query["key"], ["secret-key"])
        self.assertEqual(query["steamids"], ["76561197960434622"])

    def test_get_owned_games_returns_games(self) -> None:
        payload = {
            "response": {
                "game_count": 1,
                "games": [
                    {
                        "appid": 570,
                        "name": "Dota 2",
                        "playtime_forever": 100,
                        "playtime_windows_forever": 100,
                        "img_icon_url": "abc123",
                    }
                ],
            }
        }

        with patch(
            "steam_collector.infrastructure.steam_web_api.urlopen",
            return_value=FakeHTTPResponse(payload),
        ):
            games = self.client.get_owned_games("76561197960434622")

        self.assertEqual(len(games), 1)
        self.assertEqual(games[0].app_id, 570)
        self.assertEqual(games[0].name, "Dota 2")

    def test_get_player_summary_validates_steam_id(self) -> None:
        with self.assertRaises(SteamAPIError):
            self.client.get_player_summary("abc")

    def test_get_player_summary_raises_network_error(self) -> None:
        with patch(
            "steam_collector.infrastructure.steam_web_api.urlopen",
            side_effect=URLError("network down"),
        ):
            with self.assertRaises(SteamAPIError):
                self.client.get_player_summary("76561197960434622")
