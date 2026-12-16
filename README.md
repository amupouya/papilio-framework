<div align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/ecosystem.png">
    <img src="assets/ecosystem.gif" width="1080" alt="The colored butterflies of the Papilio ecosystem converge into the white Papilio butterfly.">
  </picture>
  <h1>Papilio</h1>
  <p>A Python framework that composes web apps, databases, workers, and the rest of the Papilio ecosystem.</p>
  <p><a href="README.fa.md">فارسی</a> · <a href="docs/README.md">Documentation</a> · <a href="CHANGELOG.md">Changelog</a></p>
</div>

## Run your first app

The starter uses Python 3.13 or 3.14, FastAPI and Dishka.
Add SQLAlchemy with SQLite using `papilio add db`. Use
`papilio-framework>=0.4.0` for the integration commands below.

```bash
python -m pip install papilio-framework
papilio new orders
cd orders
python -m pip install -e .
orders run web
```

In another terminal:

```console
$ curl -sS http://127.0.0.1:8000/health
{"data":{"name":"orders","status":"ok"},"success":true}
```

The starter discovers routers, feature providers, and CLI commands. Set the
host, port, process selection, and database connection in `config.yml`.
Project commands, including `orders health show`, run with the project's
Dishka bindings. [Configure and run a generated app](docs/README.md#configure-and-run)

## Build your way

| Layout | Where you work |
| --- | --- |
| `modular` | Each app owns a coherent area under `apps/<app>/`, with feature files inside domain, services, API and other sections. |
| `layered` | Features live in shared layers such as `apps/api/` and `apps/services/`. |
| `mvc` | Controllers, models and views have separate homes under `apps/`. |

Each layout has a `platform/` package for configuration, providers and
startup. Its `cli/Procfile` declares processes. Unit, integration and runtime
tests have their own directories. [Project layouts](docs/README.md#select-a-layout-and-add-capabilities)

```bash
papilio add app billing
papilio list integration
papilio add integration aiohttp grpc aiogram --dry-run
papilio add cache redis
papilio check --app billing
```

Use `papilio list integration` to find adapters. The shared cache recipe
adds the Redis client and configuration in the same step. Reinstall with
`python -m pip install -e .` after dependency changes.
[Add packages and integrations](docs/README.md#select-a-layout-and-add-capabilities)

## Explore the ecosystem

| Area | Package | What it provides |
| --- | --- | --- |
| HTTP | [papilio-api](https://github.com/amupouya/papilio-api) | FastAPI and Litestar integrations, typed responses and errors, pagination and rate limits. |
| Persistence | [papilio-db](https://github.com/amupouya/papilio-db) | Async SQLAlchemy, Tortoise and Oxyde tooling, with native providers and migration paths. |
| Background work | [papilio-tasks](https://github.com/amupouya/papilio-tasks) | Workers, brokers and schedules with Taskiq, FastStream and Celery. |
| Shared state | [papilio-redis](https://github.com/amupouya/papilio-redis) | Redis and Valkey, typed stores, scripts and atomic algorithms. |
| Caching | [papilio-cache](https://github.com/amupouya/papilio-cache) | Memory, Redis and layered caches. |
| Text search | [papilio-search](https://github.com/amupouya/papilio-search) | Elasticsearch and Typesense for text queries, autocomplete, facets and indexing. |
| Vector retrieval | [papilio-vector](https://github.com/amupouya/papilio-vector) | Qdrant and Chroma collections, vector queries and ingestion. |
| Graphs | [papilio-graph](https://github.com/amupouya/papilio-graph) | Neo4j access and in-memory graph and tree algorithms. |
| Security | [papilio-security](https://github.com/amupouya/papilio-security) | Passwords, JWT, MFA, signatures and encryption. |
| Application utilities | [papilio-tools](https://github.com/amupouya/papilio-tools) | Typed settings, startup discovery, validation, mapping and thread or process work. |
| Data exchange | [papilio-tabular](https://github.com/amupouya/papilio-tabular) | Typed Excel, CSV, TSV and JSONL tools. |
| Localization | [papilio-locale](https://github.com/amupouya/papilio-locale) | Language helpers, formatting and calendars. |
| Command-line UI | [papilio-cli](https://github.com/amupouya/papilio-cli) | Shared Rich presentation for project-owned commands. |
| Release operations | [papilio-relay](https://github.com/amupouya/papilio-relay) | GitHub Actions notifications for releases and pull requests. |

## Project agent instructions

Papilio 0.3 bundles [project guides](docs/README.md#project-agent-instructions)
for Codex, Claude Code and other supported clients. Choose your clients when
creating a project. Generation works offline.

```bash
papilio new orders --agent codex --agent claude
```

Open `orders/` in a fresh session. Instructions are optional and tool
installation is separate.

## Development tools

Install Graphify for cross-module navigation or ast-grep for structural
search.

```bash
papilio add tool graphify ast-grep
papilio tool graphify --help
```

The tools install in a local project environment. Graphify can index
a specific app or layer with a code-only scan.
[Native tool commands](docs/README.md#install-optional-development-tools)

## Maintain a project

[Run tests](docs/README.md#verify-the-generated-app) · [Check a scope](docs/README.md#check-part-of-a-project) · [Recover platform files](docs/README.md#recover-starter-platform-files) · [Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)
