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
in `services/` and feature registrations in `providers.py`. Add storage and
worker modules only for integrations the feature uses. The generated README
links to the health route, service, provider and CLI for the selected layout.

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

From a generated project, inspect the available capabilities and preview
only what the feature requires.

```bash
papilio list
papilio list tools
papilio add tools numeric --dry-run
papilio add redis --dry-run
```

The catalog shows which features are bundled, which register a package
dependency, and which also add project wiring. Discovery and other
dependency-free tools are included in Papilio Tools. Optional tool extras
are merged with the project's existing Tools dependency. Omit `--dry-run`
to apply the selected change. Reinstall changed dependencies with
`python -m pip install -e .` and verify the configuration with `papilio doctor`.

| Inspect | When to use it |
| --- | --- |
| `papilio list tools` | Discovery, settings, mapping, validation, sequence processing and bounded work. Basic process pools and Wings object queries ship in the base package. Select `process` for `process.isolated`, `wings` for compatible integer buffer acceleration or `numeric` for typed numeric arrays. |
| `papilio list redis` | Native data structures, coordination and counters. Use the client recipe for application wiring and `models` for typed JSON. |
| `papilio list cache` | Cache derived values locally or across workers. See [application caching](#add-caching-to-a-project) for the recipe and backend selection. |
| `papilio list graph` | Use `algo` for in-memory graph and tree analysis or a Neo4j integration for persistent relationships. |
| `papilio list vector` | Select Chroma or Qdrant for similarity retrieval. Add `dishka` alongside that backend for collection providers. |

For example, `papilio add graph algo --dry-run` and
`papilio add vector qdrant dishka --dry-run` preview dependencies only.
The application still owns client lifetime and backend configuration.

The Redis recipe adds both active and sample settings, a native
`ClientProvider` integration and an integration test. It preserves any
existing Redis section. Omit the URL inside an enabled Redis section to use
`redis://127.0.0.1:6379/0`; use `redis: null` to skip the provider. Run the
generated integration test with `PAPILIO_TEST_REDIS_URL` pointing to an
isolated service.

## Project agent instructions

The development version bundles a reviewed set of application guides.
Generation works offline. The published 0.2.0 requires a
[local profile](#custom-local-profile). Check your CLI with `papilio --version`.
Upgrading the CLI leaves existing project files untouched.

```bash
papilio new orders --agent codex --agent claude
```

This creates `AGENTS.md`, `CLAUDE.md`, five scoped Claude rules and one
shared handbook. Each entry contains the core and only the selected layout.
For the bundled version, leave `PAPILIO_STANDARDS_DIR` unset or empty.

To use the same selection across projects, set a default in your shell.

```bash
export PAPILIO_AGENTS="codex,claude"
papilio new inventory
papilio new storefront --layout layered --agent copilot
papilio new plain --no-agents
```

Repeat `--agent` to replace the entire environment selection for one
project. Duplicate IDs and shared paths produce a single file. Use
`--no-agents` on its own to suppress the default. With no selection or a blank
default, generation omits all agent files and ignores any profile path.

| ID | Project entry | Supported scope and limits |
| --- | --- | --- |
| `codex` | `AGENTS.md` | [Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md) reads one file per directory. Resolve a root `AGENTS.override.md` first. |
| `generic` | `AGENTS.md` | For tools that read this project convention. Check the client's settings. |
| `claude` | `CLAUDE.md` | [Claude Code](https://code.claude.com/docs/en/memory) reads the project entry. The bundled profile adds path-scoped rules under `.claude/rules/`. |
| `gemini` | `GEMINI.md` | [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) uses this default context filename. Workspace trust and custom names affect discovery. |
| `copilot` | `.github/copilot-instructions.md` | [Copilot repository instructions](https://docs.github.com/en/copilot/reference/custom-instructions-support) cover GitHub.com chat. Some clients also read agent files. |
| `cursor` | `AGENTS.md` | [Cursor's current rules documentation](https://docs.grok.com/build/agents-window/rules) covers Grok Build's Agents Window and Terminal UI. No duplicate MDC rule is needed. |
| `windsurf` | `AGENTS.md` | [Windsurf's current documentation](https://docs.devin.ai/desktop/devin-local/customizations) covers Devin Local. It also imports legacy `.windsurf/rules/` and `.windsurfrules` by default. |

Select only the entries your clients need. For example, a Copilot surface
that already reads your root `AGENTS.md` can use that file alone. Selecting
`copilot` as well creates a separate repository-wide entry for surfaces
that need it. Clients that load both may see the same instructions twice.
Review existing native rules and local overrides before enabling a client.

Open the generated project root in the client. Start a fresh session after
installing instructions. Paths inside each entry start at the project root,
including those in `.github/copilot-instructions.md`. Each bundled entry directs
the agent to `docs/engineering/papilio/README.md`. This index links to 17
local guides. Clients load their own entry files. Reading the linked guides
is an explicit task instruction.

| Handbook directory | When to consult it |
| --- | --- |
| `common/` | Workflow, operation contracts, tools, verification, terminal behavior and public docs. |
| `python-common/` | Python commands, concurrency, blocking work and performance. |
| `python-web/` | Python ownership, stack choices, HTTP, data, execution and delivery. |
| `guides/` | Papilio APIs, tool selection, CLI checks, data stores, workers and execution examples. |

For a paginated route, combine HTTP contracts, data access and the Papilio
pagination guidance. For a CLI change, combine the shared and Python CLI
guides. Claude's scoped rules point to the same files for matching HTTP,
data, execution, CLI and verification paths. The selected layout and project
decisions govern placement throughout.

To check discovery, ask the client to preview adding a feature without
writing files, identify the installed import for blocking I/O and show
which files and commands it consulted. Compare its answer with
`papilio add app billing --dry-run` and the application's Python environment.
The framework CLI, [optional development tools](#install-optional-development-tools)
and application dependencies have separate installations.

### Existing projects and updates

Run inside an existing starter, or append `--path PATH`. The command requires
explicit IDs and uses `[tool.papilio].layout` from the project manifest.
It ignores `PAPILIO_AGENTS`.

```bash
papilio add agents codex claude --dry-run
papilio add agents codex claude
```

The preview lists every create, identical skip and conflict. Both commands
exit unsuccessfully on conflict without installing files. Review each reported
path and compare with a fresh project of the same layout. Merge local changes
manually. Keep handwritten instructions, resolve shadowing overrides and rerun
the preview. Installation only creates missing files and skips byte-identical
ones. A deliberately customized file remains a conflict if selected again.

If you used `papilio add tool graphify --agent codex` on 0.1.x, use
`papilio add tool graphify` for tool installation and the separate command
above for instructions. Previously installed skills stay in place.

### Custom local profile

Set `PAPILIO_STANDARDS_DIR` to the absolute path of a local standards
checkout to replace the bundled guidance. This preserves the 0.2.0 contract.
A custom profile supplies its own entry and three guides. The bundled
handbook and scoped Claude rules are omitted. Invalid paths fail before
writing files. Unset the variable to return to the bundled profile.

```bash
PAPILIO_STANDARDS_DIR="$HOME/src/standards" papilio new custom --agent codex
```

Under `profiles/papilio/`, Papilio reads UTF-8 `core.md`, exactly one of
`layouts/modular.md`, `layouts/layered.md` or `layouts/mvc.md`, and the three
guides below. Each entry contains the trimmed core and selected layout
separated by one blank line, with a final newline, under 4096 UTF-8 bytes.
There is no template substitution. The core should name these paths from the
project root, including when read from the nested Copilot entry.

| Source under the profile | Verbatim project copy |
| --- | --- |
| `guides/data.md` | `docs/engineering/papilio/guides/data.md` |
| `guides/execution.md` | `docs/engineering/papilio/guides/execution.md` |
| `guides/review.md` | `docs/engineering/papilio/guides/review.md` |

This is a local snapshot. Papilio installs no skills, downloads no rules and
changes no user settings. Running the application, adding an app, checking
code and resetting platform files leave the snapshot alone. Review the
generated text and check actual client behavior separately. Creating the
files cannot guarantee that an agent reads the guides or follows every rule.

## Add caching to a project

```bash
papilio add cache
python -m pip install -e .
```

The recipe adds an application-scoped backend and binds it for web requests
and CLI commands. Memory caching works without installing Redis. The recipe
preserves existing settings and leaves your application code intact.

Before adding cache to a 0.1.x starter for the first time, compare `platform/config.py`,
`platform/discovery.py`, `platform/web.py` and `cli/scope.py` with a fresh
project of the same layout. Merge any missing cache hooks before running
`papilio add cache`. Preview platform changes with `papilio reset platform`.
The reset command leaves CLI files and integration adapters in place.

```yaml
cache:
  backend: memory
  ttl: 300
```

For shared caching, run `papilio add redis` and reinstall the project. Either
installation order works. Select `redis` to share values through the configured
`redis.url`, or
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

## Install optional development tools

Install individual tools or a list of tools from the project root.

```bash
papilio add tool graphify ast-grep --dry-run
papilio add tool graphify ast-grep
```

Papilio installs the CLIs in `.papilio/tools/` and records their
development dependency groups in `pyproject.toml`.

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
passes native arguments through. The query budget limits the output.

[Graphify documentation](https://github.com/Graphify-Labs/graphify)

### ast-grep

Use `outline` to see declarations inside a file. Use `run` to locate a
syntax pattern, or `scan` if the project has ast-grep rules.

```bash
papilio add tool ast-grep
papilio tool ast-grep --help
papilio tool ast-grep outline src/orders/platform/web.py
papilio tool ast-grep run --lang python --pattern 'await $EXPR' src/orders/apps
```

For literal text or filenames, use `rg` from your system if available.
[ast-grep](https://ast-grep.github.io/guide/quick-start.html) · [ripgrep](https://github.com/BurntSushi/ripgrep)
