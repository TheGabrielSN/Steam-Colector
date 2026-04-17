"""Modelos de dados da integracao com a Steam."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True, frozen=True)
class SteamProfile:
    steam_id: str
    persona_name: str
    profile_url: str
    avatar_url: str | None
    community_visibility_state: int | None
    profile_state: int | None

    @classmethod
    def from_api_payload(cls, payload: dict[str, Any]) -> "SteamProfile":
        return cls(
            steam_id=str(payload["steamid"]),
            persona_name=str(payload.get("personaname", "")),
            profile_url=str(payload.get("profileurl", "")),
            avatar_url=payload.get("avatarfull"),
            community_visibility_state=payload.get("communityvisibilitystate"),
            profile_state=payload.get("profilestate"),
        )


@dataclass(slots=True, frozen=True)
class OwnedGame:
    app_id: int
    name: str | None
    playtime_forever: int
    playtime_windows_forever: int | None
    playtime_mac_forever: int | None
    playtime_linux_forever: int | None
    icon_hash: str | None

    @classmethod
    def from_api_payload(cls, payload: dict[str, Any]) -> "OwnedGame":
        return cls(
            app_id=int(payload["appid"]),
            name=payload.get("name"),
            playtime_forever=int(payload.get("playtime_forever", 0)),
            playtime_windows_forever=payload.get("playtime_windows_forever"),
            playtime_mac_forever=payload.get("playtime_mac_forever"),
            playtime_linux_forever=payload.get("playtime_linux_forever"),
            icon_hash=payload.get("img_icon_url"),
        )
