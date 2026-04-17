"""Cliente HTTP para a Steam Web API."""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from steam_collector.domain.exceptions import SteamAPIError
from steam_collector.domain.models import OwnedGame, SteamProfile
from steam_collector.infrastructure.settings import SteamAPISettings


class SteamWebAPIClient:
    """Cliente sincrono baseado na Steam Web API."""

    def __init__(self, settings: SteamAPISettings) -> None:
        self._settings = settings

    def get_player_summary(self, steam_id: str) -> SteamProfile:
        data = self._get(
            interface="ISteamUser",
            method="GetPlayerSummaries",
            version="v2",
            params={"steamids": self._validate_steam_id(steam_id)},
        )
        players = data.get("response", {}).get("players", [])
        if not players:
            raise SteamAPIError("Nenhum perfil Steam foi encontrado para o steam_id informado.")
        return SteamProfile.from_api_payload(players[0])

    def get_owned_games(
        self,
        steam_id: str,
        *,
        include_app_info: bool = True,
        include_played_free_games: bool = True,
    ) -> list[OwnedGame]:
        data = self._get(
            interface="IPlayerService",
            method="GetOwnedGames",
            version="v1",
            params={
                "steamid": self._validate_steam_id(steam_id),
                "include_appinfo": self._bool_to_query_value(include_app_info),
                "include_played_free_games": self._bool_to_query_value(include_played_free_games),
            },
        )
        games = data.get("response", {}).get("games", [])
        return [OwnedGame.from_api_payload(game) for game in games]

    def get_player_summary_as_dict(self, steam_id: str) -> dict[str, Any]:
        return asdict(self.get_player_summary(steam_id))

    def get_owned_games_as_dict(
        self,
        steam_id: str,
        *,
        include_app_info: bool = True,
        include_played_free_games: bool = True,
    ) -> list[dict[str, Any]]:
        games = self.get_owned_games(
            steam_id=steam_id,
            include_app_info=include_app_info,
            include_played_free_games=include_played_free_games,
        )
        return [asdict(game) for game in games]

    def _get(
        self,
        *,
        interface: str,
        method: str,
        version: str,
        params: dict[str, str | int],
    ) -> dict[str, Any]:
        query_params = {"key": self._settings.api_key, "format": "json", **params}
        url = (
            f"{self._settings.base_url}/{interface}/{method}/{version}/?"
            f"{urlencode(query_params)}"
        )
        request = Request(url, headers={"Accept": "application/json"})

        try:
            with urlopen(request, timeout=self._settings.timeout_seconds) as response:
                payload = response.read().decode("utf-8")
        except HTTPError as exc:
            message = exc.read().decode("utf-8", errors="ignore")
            raise SteamAPIError(
                f"Erro HTTP ao chamar a Steam Web API: {exc.code} {message}".strip()
            ) from exc
        except URLError as exc:
            raise SteamAPIError(f"Falha de rede ao chamar a Steam Web API: {exc.reason}") from exc

        try:
            return json.loads(payload)
        except json.JSONDecodeError as exc:
            raise SteamAPIError("A resposta da Steam Web API nao retornou um JSON valido.") from exc

    @staticmethod
    def _bool_to_query_value(value: bool) -> int:
        return 1 if value else 0

    @staticmethod
    def _validate_steam_id(steam_id: str) -> str:
        normalized = steam_id.strip()
        if not normalized or not normalized.isdigit():
            raise SteamAPIError("O steam_id deve conter apenas digitos.")
        return normalized
