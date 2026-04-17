"""Excecoes da aplicacao."""


class SteamCollectorError(Exception):
    """Erro base do projeto."""


class SteamConfigurationError(SteamCollectorError):
    """Erro de configuracao da integracao com a Steam."""


class SteamAPIError(SteamCollectorError):
    """Erro ao consumir a Steam Web API."""
