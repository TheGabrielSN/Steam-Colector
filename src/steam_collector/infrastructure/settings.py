"""Leitura e validacao das configuracoes da Steam Web API."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from steam_collector.domain.exceptions import SteamConfigurationError

DEFAULT_STEAM_API_BASE_URL = "https://api.steampowered.com"
DEFAULT_TIMEOUT_SECONDS = 30.0
DEFAULT_ENV_FILE_NAME = ".env"
PROJECT_ROOT = Path(__file__).resolve().parents[3]


@dataclass(slots=True, frozen=True)
class SteamAPISettings:
    api_key: str
    base_url: str = DEFAULT_STEAM_API_BASE_URL
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS

    @classmethod
    def from_env(
        cls,
        environ: Mapping[str, str] | None = None,
        *,
        env_file: str | Path | None = None,
    ) -> "SteamAPISettings":
        env = cls._build_environment(environ=environ, env_file=env_file)

        api_key = env.get("STEAM_API_KEY", "").strip()
        if not api_key:
            raise SteamConfigurationError(
                "A variavel de ambiente STEAM_API_KEY e obrigatoria para conectar na Steam."
            )

        base_url = env.get("STEAM_API_BASE_URL", DEFAULT_STEAM_API_BASE_URL).strip()
        timeout_raw = env.get("STEAM_API_TIMEOUT_SECONDS", str(DEFAULT_TIMEOUT_SECONDS)).strip()

        try:
            timeout_seconds = float(timeout_raw)
        except ValueError as exc:
            raise SteamConfigurationError(
                "A variavel STEAM_API_TIMEOUT_SECONDS precisa ser numerica."
            ) from exc

        if timeout_seconds <= 0:
            raise SteamConfigurationError(
                "A variavel STEAM_API_TIMEOUT_SECONDS precisa ser maior que zero."
            )

        return cls(
            api_key=api_key,
            base_url=base_url.rstrip("/") or DEFAULT_STEAM_API_BASE_URL,
            timeout_seconds=timeout_seconds,
        )

    @staticmethod
    def _build_environment(
        *,
        environ: Mapping[str, str] | None,
        env_file: str | Path | None,
    ) -> dict[str, str]:
        env = dict(os.environ if environ is None else environ)
        file_values = _load_dotenv(env_file)

        for key, value in file_values.items():
            env.setdefault(key, value)

        return env


def _load_dotenv(env_file: str | Path | None = None) -> dict[str, str]:
    path = _resolve_env_file_path(env_file)
    if not path.is_file():
        return {}

    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        if "=" not in line:
            continue

        key, raw_value = line.split("=", 1)
        normalized_key = key.strip()
        normalized_value = raw_value.strip()

        if not normalized_key:
            continue

        values[normalized_key] = _strip_quotes(normalized_value)

    return values


def _resolve_env_file_path(env_file: str | Path | None) -> Path:
    if env_file is not None:
        return Path(env_file).expanduser().resolve()

    return PROJECT_ROOT / DEFAULT_ENV_FILE_NAME


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value
