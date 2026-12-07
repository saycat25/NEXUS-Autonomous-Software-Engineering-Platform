# NEXUS — Plataforma Autônoma de Engenharia de Software

**Fundação local-first de engenharia de software autônoma, desenvolvida com Python e DeepSeek.**

[English](README.md) | **Português (Brasil)**

O NEXUS está sendo desenvolvido como um sistema controlado de engenharia de software. A visão do projeto é analisar repositórios, planejar alterações, implementar modificações em ambientes isolados, validar os resultados e preparar pull requests revisáveis no GitHub.

O modelo de IA propõe soluções; serviços determinísticos controlam permissões e executam somente operações autorizadas.

> **Estado atual: Marco 0.1.** Este repositório contém a base da API, um analisador Python somente leitura, a integração com DeepSeek, serviços locais para desenvolvimento e verificações automatizadas de qualidade. **O NEXUS ainda não é um agente autônomo de programação e não executa o código dos repositórios analisados.**

## Funcionalidades atuais

- Endpoint de verificação de saúde da API com FastAPI.
- Endpoint para listar os projetos existentes no workspace, sem seguir links simbólicos.
- Endpoint de análise de repositórios limitado ao diretório de workspaces.
- Painel web local e responsivo para selecionar e analisar projetos pelo navegador.
- CLI instalável com os comandos `nexus doctor`, `nexus workspaces` e `nexus scan`.
- Extração via AST do Python de classes, funções, relações de herança e imports.
- Limites de quantidade e tamanho de arquivos.
- Proteções contra escape de diretório por caminhos e links simbólicos.
- Exclusão de diretórios comuns de arquivos gerados.
- Gateway centralizado para chamadas de texto à DeepSeek e respostas em modo JSON com validação.
- Serviços locais de desenvolvimento: PostgreSQL, Redis e MinIO.
- Pipeline do GitHub Actions preparado para lint, testes e verificação de tipos.

## Princípios de arquitetura

1. **Separação entre modelo e execução:** respostas de LLM são entradas não confiáveis, nunca decisões de autorização.
2. **Privilégio mínimo:** agentes terão ferramentas com permissões específicas, sem acesso irrestrito ao shell ou ao host.
3. **Descoberta somente leitura:** a análise de repositórios não importa nem executa o código analisado.
4. **Orquestração durável:** fluxos longos deverão usar Temporal, com tentativas, timeouts e checkpoints explícitos.
5. **Verificação independente:** alterações geradas deverão passar por testes, verificações de segurança e revisão independente.
6. **Aprovação humana:** publicação de alterações e operações de alto impacto exigirão aprovação.
7. **Local-first:** o ambiente inicial de desenvolvimento roda localmente; workers em nuvem serão uma etapa posterior de escala.

## Requisitos

- Python 3.12 ou 3.13
- [uv](https://docs.astral.sh/uv/)
- Git
- Docker Desktop ou Docker Engine (somente para os serviços de infraestrutura local)
- Chave de API da DeepSeek (somente para recursos que usam o modelo)

## Instalação e inicialização

### 1. Preparar as variáveis de ambiente

Linux/macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edite o arquivo `.env` e configure `DEEPSEEK_API_KEY` quando for utilizar recursos que dependem do modelo. Nunca publique esse arquivo nem suas credenciais.

### 2. Instalar as dependências

```bash
uv sync --group dev
```

### 3. Iniciar os serviços locais

```bash
docker compose -f infra/docker-compose.yml up -d
```

### 4. Iniciar a API

```bash
uv run uvicorn nexus.api.main:app --app-dir src --host 127.0.0.1 --port 8000 --reload
```

A interface e a documentação ficarão disponíveis em:

- **Painel NEXUS:** http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/docs
- Verificação de saúde: http://127.0.0.1:8000/health

## Ferramentas de terminal

Depois de instalar as dependências, use:

```bash
uv run nexus doctor
uv run nexus workspaces
uv run nexus scan meu-projeto-python
```

O comando `doctor` verifica o ambiente sem revelar credenciais; `workspaces` lista as pastas disponíveis; `scan` imprime os metadados da análise em JSON.

## Analisar um repositório

Coloque o projeto Python que deseja analisar dentro da pasta `workspaces/`. Em seguida, envie uma requisição:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/repositories/scan \
  -H 'Content-Type: application/json' \
  -d '{"path":"meu-projeto-python"}'
```

O caminho informado é relativo à pasta de workspaces. O scanner faz análise estática e não executa o projeto analisado.

## Executar as verificações de qualidade

```bash
uv run ruff check .
uv run pytest -q
uv run mypy src/nexus
```

## Configuração

As configurações ficam centralizadas em `nexus.core.config`. Copie `.env.example` para `.env` e informe sua chave em `DEEPSEEK_API_KEY` localmente. Não envie chaves, tokens, senhas ou o arquivo `.env` ao GitHub.

## Segurança — importante

A API atual **não possui autenticação de usuários** e foi projetada para uso local (`localhost`). Não a exponha diretamente à internet.

Nesta versão, nenhum código do repositório analisado é executado. Antes de adicionar execução autônoma, o projeto precisará de isolamento real (sandbox), controle de permissões, limites de recursos, proteção de segredos, auditoria e aprovação humana para operações sensíveis.

Consulte [docs/SECURITY.md](docs/SECURITY.md) antes de implantar ou conectar repositórios sensíveis.

## Documentação do projeto

- [Arquitetura](docs/ARCHITECTURE.md)
- [Roteiro de desenvolvimento](docs/ROADMAP.md)
- [Plano de implementação](docs/IMPLEMENTATION_PLAN.md)
- [Pesquisa de hospedagem](docs/HOSTING_RESEARCH.md)
- [Modelo de segurança](docs/SECURITY.md)

## Próximas etapas

O Marco 0.1 estabelece a fundação. A evolução planejada inclui indexação e inteligência de repositórios, planejamento de tarefas, agentes especializados, execução em sandbox, validação automatizada e integração controlada com pull requests do GitHub. Esses recursos futuros ainda não devem ser considerados implementados.

## Licença

Todos os direitos reservados. Este repositório é público, mas não inclui uma licença que conceda permissão de reutilização.
