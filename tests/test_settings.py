import unittest
from pathlib import Path

from steam_collector.domain.exceptions import SteamConfigurationError
from steam_collector.infrastructure.settings import SteamAPISettings


class SteamAPISettingsTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_root = Path("tests/.tmp")
        self.temp_root.mkdir(parents=True, exist_ok=True)

    def _create_env_file(self, name: str, content: str) -> Path:
        env_path = self.temp_root / name
        env_path.write_text(content, encoding="utf-8")
        return env_path

    def test_from_env_returns_settings(self) -> None:
        settings = SteamAPISettings.from_env(
            {
                "STEAM_API_KEY": "example-key",
                "STEAM_API_BASE_URL": "https://api.steampowered.com/",
                "STEAM_API_TIMEOUT_SECONDS": "15",
            }
        )

        self.assertEqual(settings.api_key, "example-key")
        self.assertEqual(settings.base_url, "https://api.steampowered.com")
        self.assertEqual(settings.timeout_seconds, 15.0)

    def test_from_env_requires_api_key(self) -> None:
        with self.assertRaises(SteamConfigurationError):
            SteamAPISettings.from_env({}, env_file=self.temp_root / "missing.env")

    def test_from_env_rejects_invalid_timeout(self) -> None:
        with self.assertRaises(SteamConfigurationError):
            SteamAPISettings.from_env(
                {
                    "STEAM_API_KEY": "example-key",
                    "STEAM_API_TIMEOUT_SECONDS": "abc",
                }
            )

    def test_from_env_loads_values_from_dotenv_file(self) -> None:
        env_path = self._create_env_file(
            "dotenv_values.env",
            "\n".join(
                [
                    "STEAM_API_KEY=dotenv-key",
                    "STEAM_API_BASE_URL=https://example.com/",
                    "STEAM_API_TIMEOUT_SECONDS=45",
                ]
            )
            + "\n",
        )

        settings = SteamAPISettings.from_env({}, env_file=env_path)
        self.assertEqual(settings.api_key, "dotenv-key")
        self.assertEqual(settings.base_url, "https://example.com")
        self.assertEqual(settings.timeout_seconds, 45.0)

    def test_from_env_prefers_process_environment_over_dotenv(self) -> None:
        env_path = self._create_env_file("dotenv_precedence.env", "STEAM_API_KEY=dotenv-key\n")

        settings = SteamAPISettings.from_env(
            {"STEAM_API_KEY": "process-key"},
            env_file=env_path,
        )

        self.assertEqual(settings.api_key, "process-key")
