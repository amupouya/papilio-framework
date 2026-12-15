# Modular starter

`papilio new orders` creates a project with an executable web process,
one feature and tests.

```text
orders/
├── config.yml
├── config.example.yml
├── pyproject.toml
├── src/orders/
│   ├── app.py
│   ├── cli/
│   │   ├── Procfile
│   │   ├── main.py
│   │   ├── run.py
│   │   └── scope.py
│   ├── platform/
│   │   ├── config.py
│   │   ├── discovery.py
│   │   ├── providers.py
│   │   └── web.py
│   └── apps/health/
│       ├── api/public.py
│       ├── contracts/services.py
│       ├── domain/data.py
│       ├── services/read.py
│       ├── cli.py
│       └── providers.py
└── tests/
    ├── unit/
    ├── integration/
    └── runtime/
```

`app.py` opens the project CLI. `cli/run.py` launches the selected Procfile
processes through Honcho. Each native process has its own startup and
shutdown. `platform/web.py` composes FastAPI, discovers feature routers, and
owns its Dishka container. `platform/providers.py` selects infrastructure
providers and is shared by the web and operator commands.

Keep each feature next to the others under `apps/`. Put transport declarations
in `api/`, protocols in `contracts/`, domain data in `domain/`, operations
in `services/` and feature registrations in `providers.py`. Add `infra/`
and `tasks/` to features that have infrastructure and background work.

## Configure and run

Change `run.host` and `run.port` in `config.yml`.

```yaml
run:
  processes: [web]
  host: 0.0.0.0
  port: 8080
```

The `fastapi` section holds HTTP metadata and documentation URL options.
`discovery.roots` controls the packages scanned for declarations, and
`discovery.api`, `discovery.providers` and `discovery.cli` control the names
of the matching sections. Explicit routers and providers can also be passed
to `create_app()`. Add custom typed settings to the project's `Config`.

Set `PAPILIO_CONFIG` to select another YAML, JSON, TOML or INI file.
Environment variables override file values, for example
`PAPILIO_RUN__PORT=9000`. Prefer the example configuration for version control.

`orders` starts the configured default processes and `orders run web` selects
one explicitly. Override the host or port once using
`orders run web --host 127.0.0.1 --port 8081`. The built-in Procfile lives
in the project package. Set `run.procfile` to use a different file.
Additional process commands go in that file and can be named on the command
line or included in `run.processes`. This is also where an installed worker
or scheduler can use its own native CLI.

The `db` section defaults to local SQLite. Set `db: null` to disable the
database provider. To connect a different SQLAlchemy backend, install its
async driver and provide the matching URL. Pool settings are optional.
The selected driver and pool supply defaults for values you leave out.

```yaml
db:
  pool_size: 10
  max_overflow: 5
  pool_timeout: 20
  pool_pre_ping: true
  options:
    echo: false
  session:
    autoflush: false
```

Use `db.options` for additional native engine options such as `connect_args`
or `isolation_level`, and `db.session` for the native session settings.

## Verify the generated app

```bash
python -m pip install --group test -e .
python -m pytest tests/unit
python -m pytest tests/integration
python -m pytest tests/runtime
```

Unit tests exercise configuration and service behavior. Integration tests
exercise application assembly, discovery, dependency injection and SQLite.
Runtime tests start the installed process runner and check real HTTP and
project-defined commands.

## Select a layout and add capabilities

```bash
papilio new orders --layout modular
papilio new backoffice --layout layered
papilio new store --layout mvc
```

All three projects use the same platform and process runner. Modular keeps
each feature under `apps/<feature>`. Layered groups features by concerns such
as `apps/api` and `apps/services`. MVC adds `apps/controllers`, `apps/models`
and `apps/views`. Each generated starter contains the same health service,
a discovered route, a Dishka provider and a feature CLI command.

From a generated project, select group options:

```bash
papilio list
papilio list tools
papilio add tools numeric
papilio add tools all
papilio add redis --dry-run
papilio add redis
python -m pip install -e .
papilio doctor
```

The catalog shows which features are bundled, which register a package
dependency, and which also add project wiring. Discovery and other
dependency-free tools are included in Papilio Tools. Optional tool extras
are merged with the project's existing Tools dependency. `tools all`
selects every optional Tools extra.

The Redis recipe adds both active and sample settings, a native
`ClientProvider` integration and an integration test. It preserves any
existing Redis section. Omit the URL inside an enabled Redis section to use
`redis://127.0.0.1:6379/0`; use `redis: null` to skip the provider. Run the
generated integration test with `PAPILIO_TEST_REDIS_URL` pointing to an
isolated service.

## Add caching to a project

```bash
papilio add cache
python -m pip install -e .
```

The recipe adds an application-scoped backend and binds it for web requests
and CLI commands. It preserves existing Redis and cache settings. Its example
uses the local Memory backend.

```yaml
cache:
  backend: memory
  ttl: 300
```

Select `redis` to share values through the configured `redis.url`, or
`layered` to keep bounded local copies in each worker. The layered backend
uses the same client for cross-worker invalidation. Set `local_ttl` in seconds
and `max_entries` to tune local storage. Use a distinct `namespace` when
deployments use the same Redis server without sharing data. Set `cache: null`
to run decorated reads directly.

```python
from papilio_cache import cache


@cache.cached
async def read_name(account_id: int) -> str:
    return await load_name(account_id)
```

Use explicit keys for identities shared by readers, batches and invalidation.
Run invalidation after the database commits. The Redis-backed object format
stores Python state and requires a cache namespace with trusted writers.

The remaining catalog options register their published dependencies.

## Add an application to an existing project

Run these commands from the project's directory.

```bash
papilio add app billing --dry-run
papilio add app billing
orders run web
orders billing show
```

The feature's public route is available at `/billing`. Papilio generates a
controller or router, typed data, a service contract and implementation, a
Dishka provider, and a feature command. The project layout determines where
each file goes. MVC also gets a view. The generated integration checks verify
the new route and command.

The command reads the package name and architecture from `[tool.papilio]`
in `pyproject.toml`. A conflicting path is reported before generation.
Use `--path` to target a different project directory.

## Check part of a project

Install the generated dev group with `python -m pip install --group dev -e .`.
In the project directory, `papilio check` runs Ruff lint, Ruff formatting
checks and Pyright. It uses the project `.venv` when available. Use
`--python PATH` for another project interpreter.

```bash
papilio check
papilio check --app health
papilio check --app billing --app health
papilio check --layer api --tool pyright
papilio check --app billing --layer services --tool ruff --fix
```

Layered and MVC selectors resolve the app across the existing layers.
Modular selectors resolve its source package. Combining app and layer
selectors checks their intersection. Pyright follows imports to resolve
types. The default checks report findings and `--fix` applies Ruff's safe
fixes and formatting. The command carries the individual tools' failure
status through to the caller.

Ruff's path selection follows the same scope model as
[Laravel Pint's path checks](https://laravel.com/docs/12.x/pint) and
[.NET format include filters](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format).

## Recover starter platform files

```bash
papilio reset platform
papilio reset platform --file web.py --apply
papilio reset platform --apply
```

The first command previews the template differences. Apply selected paths
with `--file` or all changed starter-owned platform paths with `--apply`.
Changed originals are copied to `.papilio/backups/platform-*` before the
first write. The backup manifest records replaced paths and files restored
from absence. App code, project YAML and custom integration modules keep
their existing ownership.

## Add agent instructions and skills

```bash
papilio add agents codex claude --dry-run
papilio add agents codex claude
papilio add agents all
```

Papilio adds a project entrypoint in `AGENTS.md`, the shared web standards,
and scenario guides under `guides/`. Existing files stay under your
ownership. The generated index covers every published Papilio package,
and the performance guide explains what to compare before selecting a tool.

| Profile | Instruction path | Skill directory |
| --- | --- | --- |
| Codex | `AGENTS.md` | `.agents/skills` |
| Claude Code | `CLAUDE.md` | `.claude/skills` |
| GitHub Copilot | `.github/copilot-instructions.md` | `.github/skills` |
| Cursor | `.cursor/rules/papilio.mdc` | `.cursor/skills` |
| Gemini CLI | `GEMINI.md` | `.gemini/skills` |
| Windsurf | `.windsurf/rules/papilio.md` | `.windsurf/skills` |
| Generic | `AGENTS.md` | `.agents/skills` |

The nine skills route tasks for HTTP, databases, security, text search,
vector retrieval, graphs, caching, background work, and data tools to their
respective guides. The generated placement map gives file locations for
Modular, Layered and MVC projects. The same application standards sit behind
each adapter.
See the [Agent Skills specification](https://agentskills.io/specification)
for discovery through `SKILL.md` frontmatter.

## Install optional development tools

Install a tool from the project root. Add `--agent` for each profile that
should also get its Skill.

```bash
papilio add tool graphify --agent codex --agent claude --dry-run
papilio add tool graphify --agent codex --agent claude
papilio add tool ast-grep
```

Papilio installs the CLI in `.papilio/tools/` and records its
development dependency group in `pyproject.toml`. Without `--agent` it
installs only the tool. Use `--agent all` for every supported profile.
The same native commands work in your shell and in shell-enabled agents.

### Graphify

Use Graphify to follow relationships between modules. Start with a
local code index and reuse it for focused queries.

```bash
papilio tool graphify --help
papilio tool graphify extract src --code-only --out .papilio/graphs/project
papilio tool graphify query "How does create_app compose the container?" \
  --graph .papilio/graphs/project/graphify-out/graph.json --budget 700 --depth 2
papilio tool graphify explain create_app \
  --graph .papilio/graphs/project/graphify-out/graph.json
papilio tool graphify path create_app providers \
  --graph .papilio/graphs/project/graphify-out/graph.json
```

Replace `src` with the path to one app, layer or the platform and give the
graph a separate output directory under `.papilio/graphs/`. Pass that
graph's path to `query`, `path`, `explain`, or `affected`. The launcher
passes native arguments through and disables Graphify's automatic refresh
of user-scope skills. Verify the source locations before editing. The
query budget limits the excerpt sent to the agent.

[Graphify documentation](https://github.com/Graphify-Labs/graphify)

### ast-grep

Use `outline` to see declarations inside a file. Use `run` to locate a
syntax pattern, or `scan` if the project has ast-grep rules.

```bash
papilio add tool ast-grep --agent codex
papilio tool ast-grep --help
papilio tool ast-grep outline src/orders/platform/web.py
papilio tool ast-grep run --lang python --pattern 'await $EXPR' src/orders/apps
```

For literal text or filenames, use `rg` from your system if available.
[ast-grep](https://ast-grep.github.io/guide/quick-start.html) · [ripgrep](https://github.com/BurntSushi/ripgrep)
