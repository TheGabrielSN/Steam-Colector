# Escopo Atual

## Visao Geral

O projeto tem como objetivo coletar dados da Steam e disponibiliza-los em formatos reutilizaveis por outras camadas de visualizacao e analise.

## Objetivos

- Coletar dados de perfil de usuario.
- Mapear jogos disponiveis na biblioteca.
- Registrar tempo de jogo total e por titulo.
- Organizar conquistas por jogo.
- Permitir exportacao futura para formatos como JSON, CSV ou persistencia local.

## Implementado Nesta Etapa

- Configuracao da Steam Web API por variaveis de ambiente.
- Cliente HTTP para consulta a metodos iniciais da Steam Web API.
- Servico de conexao para perfis e jogos possuidos.
- CLI simples para validar credenciais e consultar dados publicos.

## Limites Atuais

- Nenhum mecanismo de persistencia foi implementado.
- Nenhuma interface grafica foi criada.
- Ainda nao ha coleta de conquistas.
- Ainda nao ha normalizacao ou armazenamento dos dados retornados.

## Arquitetura Inicial

- `application`: casos de uso e orquestracao da aplicacao.
- `domain`: entidades, regras de negocio e contratos.
- `infrastructure`: integracoes externas, persistencia e adaptadores.
- `presentation`: interfaces de entrada e saida, como CLI ou endpoints futuros.
- `data`: armazenamento local de dados temporarios ou intermediarios.
- `exports`: arquivos prontos para consumo por ferramentas externas.
- `tests`: estrutura reservada para testes automatizados.

## Entregas Previstas

1. Implementar a coleta de conquistas e tempo de jogo detalhado.
2. Normalizar os dados coletados.
3. Preparar mecanismos de exportacao.
4. Expor os dados para visualizacao externa.
