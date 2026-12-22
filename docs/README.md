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
│   │   ├── installed.py
│   │   ├── integrations/
│   │   ├── providers.py
│   │   └── web.py
│   └── apps/health/
│       ├── api/health.py
│       ├── domain/health.py
│       ├── services/health.py
│       ├── cli/health.py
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

Each app groups a coherent area under `apps/<app>/`. Inside it, group each
section by capability. For example, product data, types, errors and domain
contracts live together in `domain/products.py`. Use `services/products.py`,
`api/products.py` and `cli/products.py` for operations and interfaces. The app
registers dependencies in `providers.py`. Add storage and worker modules when needed.
The generated README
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

Run `papilio add db` to generate the `db` section with local SQLite. Set `db: null` to disable the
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
each app under `apps/<app>`, with feature files inside its sections. Layered groups features by concerns such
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

`papilio add graph algo --dry-run` previews a dependency.
`papilio add vector qdrant --dry-run` also previews the client wiring.

The Redis recipe adds both active and sample settings, a native
`ClientProvider` integration and an integration test. It preserves any
existing Redis section. Omit the URL inside an enabled Redis section to use
`redis://127.0.0.1:6379/0`; use `redis: null` to skip the provider. Run the
generated integration test with `PAPILIO_TEST_REDIS_URL` pointing to an
isolated service.

## Project agent instructions

Papilio 0.3 bundles a reviewed set of application guides.
Generation works offline. Version 0.2.0 requires a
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

## Choose integrations

Start with `papilio list integration`. For example, an app that calls an
upstream service, accepts bot updates and shares an HTTP quota can run

```bash
papilio add integration aiohttp aiogram --dry-run
papilio add integration aiohttp aiogram
papilio add ratelimit redis
python -m pip install --group test -e .
papilio doctor
python -m pytest
```

Each recipe registers its dependencies and adds missing configuration sections.
The CLI preserves existing values, including `null`. Change an existing backend
in `config.yml` explicitly. Run `papilio add integration all --dry-run` to see
one default for every adapter. Omit the flag to install the full set of
recipes. Backend alternatives and package-only extras remain separate choices.

| Command | What the application gets |
| --- | --- |
| `papilio add db` | SQLAlchemy sessions via Papilio DB with a local SQLite URL. |
| `papilio add integration aiohttp httpx grpc` | App-scoped `aiohttp.ClientSession`, `httpx.AsyncClient` and `grpc.aio.Channel`. Pass the channel to a generated stub. TLS is on by default. |
| `papilio add integration elasticsearch typesense` | Native search providers. Supply the Typesense key through `PAPILIO_TYPESENSE__API_KEY`. |
| `papilio add integration neo4j qdrant chroma` | A graph connection and async vector clients. Qdrant uses memory until a URL is configured. |
| `papilio add cache layered` | A local cache over the app's Redis client. |
| `papilio add ratelimit` | A process-local HTTP quota. |
| `papilio add aiogram` | A bot factory, a sample `/ping` handler and an optional polling process. |
| `papilio add tasks all` | Taskiq and Celery in memory, plus FastStream with RabbitMQ. |

`pyproject.toml` records the selection under `tool.papilio.integrations`.
The CLI maintains `platform/installed.py`. Customize the individual adapters
in `platform/integrations/` and declare feature handlers under `apps/`. The
Procfile in `cli/` launches the web and task targets in `platform/`.
Repeating a recipe preserves local edits
to its adapter. A conflicting new file or edited registry stops the update.

For a 0.3.0 or earlier starter, generate a fresh project with the same layout
and name in a separate directory. Apply the intended recipes there, including
`papilio add db` if needed. Review and merge the manifest, platform wiring,
CLI, settings and tests with your existing features. The CLI rejects older
layouts without the integration registry.

### Size client pools

After `papilio add integration aiohttp httpx`, inject `ClientSession` or
`AsyncClient` into the service that makes outbound calls. Each client owns
its own pool. Reuse it across requests and close individual streaming
responses promptly. The app closes the clients at shutdown.

```yaml
aiohttp:
  timeout: 10
  connect_timeout: 2
  limit: 40
  limit_per_host: 10
  keepalive_timeout: 15
httpx:
  timeout: 10
  connect_timeout: 3
  pool_timeout: 2
  max_connections: 40
  max_keepalive_connections: 10
  keepalive_expiry: 5
```

All durations are in seconds. In [aiohttp](https://docs.aiohttp.org/en/stable/client_reference.html#aiohttp.ClientTimeout),
`timeout` covers the whole request and `connect_timeout` includes waiting
for a free connection. A zero connector limit removes that cap. With
[HTTPX](https://www.python-httpx.org/advanced/timeouts/), `timeout` supplies
the default for each phase. `pool_timeout` bounds only the wait for an
available connection. The keep-alive options control idle connection reuse.

Each process owns its pools. Four web workers with an HTTPX limit of 40
can together use 160 connections to a single upstream. Include task workers
and replicas when sizing against an upstream budget. Run `papilio doctor`
to check the YAML. Environment overrides use the same fields, for example
`PAPILIO_HTTPX__POOL_TIMEOUT=2`.

## Add capabilities inside an app

The modular layout supports several capabilities inside one app.

```bash
papilio add app shop
papilio add feature products --app shop --dry-run
papilio add feature products --app shop
papilio add feature orders --app shop
python -m pip install --group test -e .
python -m pytest
```

```text
apps/shop/
├── domain/
│   ├── shop.py
│   ├── products.py
│   └── orders.py
├── services/
│   ├── shop.py
│   ├── products.py
│   └── orders.py
├── api/
│   ├── shop.py
│   ├── products.py
│   └── orders.py
├── cli/
│   ├── shop.py
│   ├── products.py
│   └── orders.py
└── providers.py
```

The app's starter capability is named after the app. A new product capability
gets an independent `/shop/products` route and `orders shop products show`
command, alongside `/shop` and `orders shop show`. It includes a test exercising
both interfaces. Domain data and its protocol share `domain/products.py`.
Split a feature file into a package when the responsibility requires more files.

Keep handlers in the app that owns the feature. For example, use
`stream/products.py` for FastStream events, `taskiq/products.py` for Taskiq
jobs and `celery/products.py` for Celery tasks. Add only the sections you use.
The feature command requires a modular project and an existing app. It adds
the service binding to the app's starter `providers.py`. If the CLI cannot
identify the starter imports and provider, it leaves the file alone and tells
you to register the service. Preview the changes with `--dry-run`.

For projects generated with 0.5.0 or earlier, compare with a fresh starter
before adopting this layout. Move the app's domain data and contracts into
feature files, keep bindings in `providers.py`, move CLI commands into `cli/`,
and update imports and CLI registration. When splitting a worker module
such as `stream.py`, move its handlers into `stream/<feature>.py`.
Existing projects keep their files when the framework CLI is upgraded.

## Write a feature command

The generated `apps/shop/cli/products.py` declares `cli = Commands()`.
Append a command to that file and run `orders shop products details`.

```python
@cli.command()
async def details(reader: FromDishka[ProductsReader]) -> None:
    status = reader.read()
    Terminal().json({"name": status.name, "status": status.status})
```

Typer parses regular arguments and options. Dishka resolves `FromDishka`
parameters from the existing providers in the app. Help and invalid input
skip the command scope. Each invocation opens its own container, configured
command context and request scope. The scope closes on success and failure.

Register `@cli.error_handler(ProductNotFound)` on a synchronous function
that takes the exception and returns a message. The CLI writes that message
to stderr after cleanup and exits with code 1. For project defaults pass
`error_handlers={ProductNotFound: format_missing}` to `create_cli` in
`app.py`. A group handler for the same exception takes precedence.
Unhandled exceptions propagate. Typer reports usage errors with code 2.

When upgrading, install `papilio-cli[dishka]>=0.2.0,<0.3` and update
`cli/main.py` together with the feature commands. Discovery looks for
`Commands` instances. Keep synchronous process commands such as `run` on
the root Typer app.

## Run background work

Choose a default transport for each engine. List the combinations with
`papilio list tasks`. For example, in a fresh project with a reachable Redis
server, run

```bash
papilio add tasks taskiq --broker redis
python -m pip install -e .
orders run web taskiq
```

`papilio add tasks faststream --broker kafka` and
`papilio add tasks celery --broker rabbit` add independent engines. Set their
connection details separately. Task broker URLs are independent of `redis.url`.
Check the generated health handlers in the `taskiq`, `stream` and `celery`
sections. Each exports a native `router`. In a modular project, Taskiq loads
`apps/health/taskiq/health.py`, FastStream loads `apps/health/stream/health.py`
and Celery loads `apps/health/celery/health.py`.
Bot handlers live under `apps/health/bot/health.py`. Startup discovers the handlers and
the provider exposes the corresponding producer or app.

Each external task engine has one import target module next to `platform/web.py`.
The process names stay the same across transports.

| Process | Target in the orders example |
| --- | --- |
| `faststream` | `orders.platform.faststream:create_app --factory` |
| `taskiq` | `orders.platform.taskiq:create_broker` |
| `taskiq-beat` | `orders.platform.taskiq:create_scheduler` |
| `celery` and `celery-beat` | `orders.platform.celery:app` |

The worker registers subscribers. A FastStream producer opens on first use
and publishes without loading subscribers. With Taskiq on Core NATS,
`taskiq.queue` selects the default subject and queue group. Workers in one
group share jobs. Start the worker before publishing to Core NATS.

For a durable Taskiq queue, enable JetStream on the NATS server and select
the pull broker. Add another instance with `--name` to keep its configuration,
worker, scheduler, and producer separate.

```bash
papilio add tasks taskiq --broker nats-jetstream
papilio add tasks taskiq --broker redis --name reports
papilio add tasks faststream --broker nats --name events
python -m pip install -e .
orders run taskiq taskiq-reports faststream-events
```

The default worker loads `router`. The two named workers load
`reports_router` from the `taskiq` section and `events_router` from `stream`.
Their configuration sections and Dishka components are `taskiq_reports`
and `faststream_events`. For example, use
`await scope.get(RedisListProducer, component="taskiq_reports")`.
The scheduler for `taskiq-reports` is `taskiq-reports-beat`.

```yaml
taskiq:
  url: nats://127.0.0.1:4222
  queue: jobs
  stream_name: orders_jobs
  stream_config:
    retention: workqueue
  consumer_config:
    max_deliver: 5
  broker_options:
    pull_consume_batch: 10
faststream_events:
  url: nats://127.0.0.1:4222
  broker_options:
    name: orders-events
```

Each Taskiq and FastStream instance accepts the native broker's YAML-compatible
constructor options in `broker_options`. Keep arguments already supplied by
the integration, such as the URL, in their own fields. Python objects and
callbacks belong in the generated broker factory. FastStream selects JetStream
per event using `NatsEvent(..., stream="orders")` on its NATS broker.

If Honcho logs `SIGKILL` when stopping a Taskiq worker after delivery, check
that the broker has time to shut down. On supported platforms, the optional
`taskiq[uv]` extra lets the native worker run with uvloop. Test shutdown with
your workload before deploying.

Existing projects keep their original CLI targets on repeated adds. To move
an existing worker, compare a fresh project with the same engine and broker,
copy its platform module, and update the corresponding Procfile commands
together. Preserve any local startup and shutdown hooks.

Only `web` starts by default. External transports add worker names to the
Procfile. Start `taskiq-beat` or `celery-beat` separately when schedules are
needed. The in-memory Taskiq runner and eager Celery example run in process.
Use an external broker for work crossing process boundaries.

### Use async services in a Celery task

Run `papilio add tasks celery --broker redis`, reinstall the project and run
`orders run celery`. The generated health task calls the same service as the
web route. In the feature's Celery module, keep the generated router and
place `@async_task` immediately below `@router.task()`.

```python
from dishka import FromDishka

from orders.apps.health.domain.health import HealthReader
from orders.platform.integrations.celery_runtime import async_task


@router.task()
@async_task
async def ping(reader: FromDishka[HealthReader]) -> str:
    return reader.read().status
```

Publish only the business arguments. Dishka resolves the annotated
dependencies in the worker. Plain synchronous tasks can use `@router.task()`
alone. Keep blocking code and Celery's thread-local request operations in
synchronous tasks. For async handlers, the worker waits for the coroutine's
result and propagates its exceptions to Celery.

The first async task starts an AnyIO event loop in a dedicated thread in
that worker process. Subsequent tasks reuse the application container,
including HTTP clients, Redis and the DB engine. Each task gets a fresh
request scope, including its own DB session, with cleanup on success and
failure. Normal worker shutdown closes the container and stops the loop.
The eager example owns its own loop until the producer app closes. Eager
calls block the calling thread. Prefer an external worker for a web app.

For external brokers, size Celery's connection and producer pools separately
from your web, database and Redis client pools.

```yaml
celery:
  url: redis://127.0.0.1:6379/0
  broker_pool_limit: 10
  broker_pool_acquire_timeout: 2
```

The default limit is 10. A zero limit disables pooling. The wait for a free
slot is unbounded by default. Set an acquisition timeout in seconds to
bound that wait. Worker concurrency is configured separately.

If the project already uses 0.4.0 adapters, generate the same recipes in
a fresh project and merge the manifest, adapters, worker, handler and tests.
Reapplying a recipe preserves existing files and YAML values. Check the
generated Celery runtime and its AnyIO requirement together.

## Limit HTTP requests

`papilio add ratelimit` installs the Papilio API memory middleware.
`papilio add ratelimit redis` also installs the Redis client and selects
shared quotas on first setup. For an existing memory configuration, change
`ratelimit.backend` to `redis` after adding the recipe.

```yaml
ratelimit:
  backend: redis
  quota: 60/minute
  prefix: orders-production
```

The fixed quota covers every HTTP route, including health checks, by client
address. Verify the trusted proxy configuration before relying on that
address. Use a distinct prefix per deployment sharing Redis. Set
`ratelimit.quota: null` to keep route limits while disabling the global
quota. Set `ratelimit: null` to disable both.

The generated `rate_limit` dependency uses the configured backend for rolling
quotas. Add it to a controller, router or individual endpoint. The controller
and endpoint quotas below both apply alongside the global quota.

```python
from papilio_api.fastapi import Controller, get

from orders.platform.integrations.ratelimit import rate_limit


class Reports(Controller):
    path = "/reports"
    dependencies = [rate_limit("30/minute", scope="reports")]

    @get(
        "/{report_id}",
        dependencies=[
            rate_limit(
                "5/minute",
                scope="reports.download",
                key=lambda request: request.path_params["report_id"],
            )
        ],
    )
    async def download(self, report_id: str) -> str:
        return report_id
```

By default the key is the client address. A custom key receives a request
and returns a string. For account limits, resolve a trusted identity before
the limit runs. Keep scopes distinct for independent counters. A plain string
on Papilio API's native `rate_limit=` decorator uses its own local strategy.

## Use bots with or without a configured token

`papilio add aiogram` needs no token. No bot process, webhook registration or
credential storage starts automatically. Pick the credential owner first.

- For one bot, load `PAPILIO_AIOGRAM__TOKEN` from the process secret store.
  Select `telegram` (default) or `bale` with `PAPILIO_AIOGRAM__PLATFORM`.
  Inject `aiogram.Bot` for outbound calls or run `orders run bot` for polling.
  The application closes the injected session. Run one poller per token.
- For tenant-owned bots, inject `BotFactory`. Resolve the authorized tenant's
  platform and token through the application's credential service. A database
  can hold a secret reference or an encrypted credential. Keep decryption and
  rotation in that service. The factory has no bot registry or database schema.
- For a compatible private API, configure a trusted HTTPS
  `aiogram.custom_api_base` and select `custom`. Keep the server address under
  deployment control. Never derive it from a webhook body or a user's URL.

```python
from pydantic import SecretStr

from orders.platform.integrations.aiogram import BotFactory, Platform


async def notify(bots: BotFactory, token: SecretStr, platform: Platform, chat_id: int) -> None:
    async with bots.create(token, platform=platform) as bot:
        await bot.send_message(chat_id, "Order shipped")
```

For webhooks, build a dispatcher once at startup with `build_dispatcher()`.
Authenticate the request using the chosen platform's supported mechanism,
select the authorized bot from a server-side mapping, then dispatch the
validated payload. The sample handler returns a method for the caller to send.

```python
from typing import Any

from aiogram import Bot, Dispatcher
from aiogram.methods import TelegramMethod


async def handle_update(dispatcher: Dispatcher, bot: Bot, body: dict[str, Any]) -> None:
    result = await dispatcher.feed_raw_update(bot, body)
    if isinstance(result, TelegramMethod):
        await bot(result)
```

Keep bot tokens out of URLs you expose, logs, test fixtures and committed
configuration. Use either [polling](https://docs.aiogram.dev/en/latest/dispatcher/long_polling.html)
or [webhooks](https://docs.aiogram.dev/en/latest/dispatcher/webhook.html)
for the same Telegram bot. The Bale preset uses [Bale's API](https://docs.bale.ai/)
through [aiogram's custom server support](https://docs.aiogram.dev/en/latest/api/session/custom_server.html).
Check token format, update schemas and the specific methods on the target
service before deployment. The generated tests dispatch synthetic updates offline.

## Add caching to a project

```bash
papilio add cache
python -m pip install -e .
```

The recipe adds an application-scoped backend and binds it for web requests
and CLI commands. Memory caching works without installing Redis. The recipe
preserves existing settings and leaves your application code intact.

```yaml
cache:
  backend: memory
  ttl: 300
```

For shared caching, run `papilio add cache redis` or `papilio add cache layered`
and reinstall the project. Both include Redis. For an existing cache section,
set `backend` explicitly. Select `redis` to share values through `redis.url`
or `layered` to keep bounded local copies in each worker. The layered backend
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
