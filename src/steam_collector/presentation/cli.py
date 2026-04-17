"""CLI inicial para validar e consumir a conexao com a Steam."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, is_dataclass

from steam_collector.application.steam_connection_service import SteamConnectionService
from steam_collector.domain.exceptions import SteamCollectorError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="steam-collector",
        description="Coleta dados de perfis e biblioteca da Steam via Steam Web API.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    test_connection_parser = subparsers.add_parser(
        "test-connection",
        help="Valida a configuracao e busca o perfil de um usuario Steam.",
    )
    test_connection_parser.add_argument("--steam-id", required=True, help="Steam ID 64 do usuario.")

    profile_parser = subparsers.add_parser("profile", help="Busca os dados publicos do perfil.")
    profile_parser.add_argument("--steam-id", required=True, help="Steam ID 64 do usuario.")

    owned_games_parser = subparsers.add_parser(
        "owned-games",
        help="Busca a biblioteca publica do usuario.",
    )
    owned_games_parser.add_argument("--steam-id", required=True, help="Steam ID 64 do usuario.")
    owned_games_parser.add_argument(
        "--without-app-info",
        action="store_true",
        help="Nao solicita metadados extras dos jogos.",
    )
    owned_games_parser.add_argument(
        "--without-free-games",
        action="store_true",
        help="Nao inclui jogos gratuitos jogados.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        service = SteamConnectionService.from_env()

        if args.command == "test-connection":
            result = service.test_connection(args.steam_id)
            print(json.dumps(_serialize(result), indent=2, ensure_ascii=False))
            return 0

        if args.command == "profile":
            result = service.get_profile(args.steam_id)
            print(json.dumps(_serialize(result), indent=2, ensure_ascii=False))
            return 0

        if args.command == "owned-games":
            result = service.get_owned_games(
                args.steam_id,
                include_app_info=not args.without_app_info,
                include_played_free_games=not args.without_free_games,
            )
            print(
                json.dumps(
                    _serialize(result),
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return 0
    except SteamCollectorError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 1


def _serialize(value: object) -> object:
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, list):
        return [_serialize(item) for item in value]
    return value
