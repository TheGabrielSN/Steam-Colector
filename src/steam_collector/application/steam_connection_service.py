"""Servicos de alto nivel para integracao com a Steam."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from steam_collector.domain.models import OwnedGame, SteamProfile
from steam_collector.infrastructure.settings import SteamAPISettings
from steam_collector.infrastructure.steam_web_api import SteamWebAPIClient


class SteamConnectionService:
    """Orquestra a comunicacao com a Steam Web API."""

    def __init__(self, client: SteamWebAPIClient) -> None:
        self._client = client

    @classmethod
    def from_env(
        cls,
        environ: Mapping[str, str] | None = None,
        *,
        env_file: str | Path | None = None,
    ) -> "SteamConnectionService":
        settings = SteamAPISettings.from_env(environ, env_file=env_file)
        return cls(client=SteamWebAPIClient(settings=settings))

    def test_connection(self, steam_id: str) -> SteamProfile:
        return self.get_profile(steam_id)

    def get_profile(self, steam_id: str) -> SteamProfile:
        return self._client.get_player_summary(steam_id=steam_id)

    def get_owned_games(
        self,
        steam_id: str,
        *,
        include_app_info: bool = True,
        include_played_free_games: bool = True,
    ) -> list[OwnedGame]:
        return self._client.get_owned_games(
            steam_id=steam_id,
            include_app_info=include_app_info,
            include_played_free_games=include_played_free_games,
        )
