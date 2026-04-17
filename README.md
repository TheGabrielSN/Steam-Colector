# Steam Collector

Projeto em Python para coletar, organizar e preparar informacoes da Steam para outras formas de visualizacao.

## Status

O projeto ja possui uma integracao inicial com a Steam Web API para validar conexao, consultar perfil publico e listar jogos da biblioteca.

## Objetivo

Centralizar a coleta de dados da Steam e preparar esses dados para consumo por dashboards, relatorios, bancos de dados ou outras interfaces.

## Escopo Atual

- Conexao com a Steam Web API por chave de acesso.
- Consulta de perfil publico por `steam_id`.
- Consulta de jogos da biblioteca por `steam_id`, quando o perfil permitir.
- Separacao da aplicacao em camadas para facilitar manutencao e testes.
- Registro obrigatorio de alteracoes em `log.md`.

## Estrutura Atual

```text
.
|-- .gitignore
|-- README.md
|-- log.md
|-- pyproject.toml
|-- data/
|   |-- processed/
|   `-- raw/
|-- docs/
|   `-- escopo.md
|-- exports/
|-- src/
|   `-- steam_collector/
|       |-- __main__.py
|       |-- application/
|       |-- domain/
|       |-- infrastructure/
|       `-- presentation/
`-- tests/
```

## Configuracao

1. Gere uma chave de Web API da Steam.
2. Preencha o arquivo `.env` com a chave em `STEAM_API_KEY`.
3. Opcionalmente, defina `STEAM_API_BASE_URL` e `STEAM_API_TIMEOUT_SECONDS`.

Exemplo de `.env`:

```dotenv
STEAM_API_KEY=sua_chave
STEAM_API_BASE_URL=https://api.steampowered.com
STEAM_API_TIMEOUT_SECONDS=30
```

O projeto passa a carregar automaticamente o `.env` na inicializacao. Se uma variavel tambem estiver exportada no ambiente do sistema, o valor do ambiente tem prioridade.

Exemplo no PowerShell, se quiser sobrescrever manualmente:

```powershell
$env:STEAM_API_KEY="sua_chave"
```

## Uso

Executar o teste de conexao:

```powershell
poetry run steam-collector test-connection --steam-id 76561197960434622
```

Buscar perfil:

```powershell
poetry run steam-collector profile --steam-id 76561197960434622
```

Buscar jogos da biblioteca:

```powershell
poetry run steam-collector owned-games --steam-id 76561197960434622
```

## Observacoes

- A Steam Web API exige HTTPS e chave de autenticacao para os metodos protegidos.
- Dados de biblioteca dependem da visibilidade publica do perfil ou de permissoes associadas a chave.
- O detalhamento funcional do projeto esta em `docs/escopo.md`.
