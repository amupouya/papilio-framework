# Changelog

## 0.8.0

- Add optional Redis result tracking for FastStream and Taskiq with
  `papilio add tasks ... --results redis` and Papilio Tasks 4.2.
- Register result readers in Dishka and give each worker its own configurable
  key namespace and expiration time. FastStream reuses the project Redis client.
- Enable results on existing generated workers without overwriting local edits.
  Check the Redis settings with `papilio doctor`.

## 0.7.0

- Start with an empty apps package in all layouts. Create an empty app with
  `papilio add app`. The feature command and automatic provider edits are gone.
- Install Taskiq, FastStream, Celery and bot infrastructure without adding
  sample handlers. Keep test-only handlers inside the tests.
- Run multiple named Taskiq and FastStream workers. Configure broker options
  and choose Core NATS or NATS JetStream for Taskiq.
- Use Papilio API 0.2 with Redis or memory quotas. Set `limits` on controllers
  and routers and use `@rate_limit` on handlers. The project keeps the
  configured backend even with no global quota.
- Existing projects keep their app files. Review generated integrations and
  [worker entrypoints](docs/README.md#run-background-work) before upgrading.

## 0.6.0

- Generate async feature commands with `papilio-cli[dishka]` 0.2.
  Use the app's providers for `FromDishka` parameters and register expected
  errors on the command group or project. Each CLI instance owns its groups.
- Generate worker and scheduler targets alongside `platform/web.py`. Start
  them with the same project commands. Repeating an add keeps existing CLI
  targets in place. See the [migration example](docs/README.md#run-background-work).
- Open producer scopes on demand. FastStream publishers no longer register
  consumer routes during web or worker startup.
- Use the configured queue as the Taskiq Core NATS queue group so workers
  share jobs on the same subject.
- Use `Generator` and `AsyncGenerator` for generated resource providers,
  lifespans and test fixtures that yield values.

- Group modular apps by area and files within each section by feature.
  Combine domain records and contracts in `domain/<feature>.py`.
- Generate one `providers.py` per modular app and add feature bindings there.
- Add `papilio add feature products --app shop` with namespaced API and CLI
  examples and tests. Existing feature files are preserved on collision.
- Discover handlers in each app's `stream/`, `taskiq/` and `celery/` sections,
  with one file per feature.

## 0.5.0

Upgrade with `python -m pip install --upgrade papilio-framework`. Create a
fresh starter to use the HTTP pool options and async Celery task recipe.
Existing project files stay in place when upgrading the CLI. Merge the
updated adapters, Celery runtime, handlers, worker entrypoint, manifest and
tests from a fresh starter with the same layout. Keep the AnyIO requirement
with the Celery runtime.

- Configure aiohttp and HTTPX pool limits, idle connection reuse and timeouts.
  Check the selected values with `papilio doctor`.
- Inject async services into Celery tasks with `@async_task`. Reuse clients
  within each worker process and release request resources after every task.
- Configure Celery broker pool size and acquisition timeout independently.
  Existing generated projects can merge the updated recipes from a fresh starter.

## 0.4.0

Upgrade with `python -m pip install --upgrade papilio-framework`. Run
`papilio list integration` to see the available adapters. In a new project,
preview a selection with `papilio add integration aiohttp grpc aiogram --dry-run`.

**Migration for existing projects** — Upgrading the CLI leaves your project
files unchanged. Generate a fresh starter with the same name and layout in
a separate directory, add the integrations you use, then compare and merge
the manifest, platform, CLI, configuration and tests before running recipes
in the existing project.

- Start with FastAPI, Dishka, settings and a web process. SQLAlchemy and
  SQLite now require `papilio add db`.
- Add native clients, search, graph, vector and cache providers with
  `papilio add integration`. Shared cache recipes include Redis.
- Generate Taskiq, FastStream and Celery handlers, producers and explicit
  worker processes for the chosen transports.
- Add in-memory and shared HTTP quotas and optional aiogram clients for
  Telegram, Bale and custom Bot API servers. Polling is opt-in.

## 0.3.0

Upgrade with `python -m pip install --upgrade papilio-framework`. Create a
project with `papilio new orders --agent codex --agent claude` or preview
instructions in an existing project with `papilio add agents codex claude --dry-run`.

- Bundle application instructions for `papilio new --agent` and
  `papilio add agents`. Share local engineering, Python, web and Papilio
  guides across selected clients. Include scoped rules for Claude Code.
- Keep the 0.2.0 custom profile behavior when `PAPILIO_STANDARDS_DIR` is set.
  Unset it to generate the bundled guides. Existing files stay untouched.
- Explain when to use Papilio Tools, Redis, cache, graph and vector packages
  in `papilio list`. Distinguish dependency previews from setup recipes.
- Link the generated README to the health feature for the selected layout.

## 0.2.0

Upgrade with `python -m pip install --upgrade papilio-framework`. Existing
project files stay unchanged. This release includes the cache recipe from
the 0.1.2 Git tag, which was never distributed on PyPI.

### Upgrading from 0.1.x

- Agent guides and skills are no longer bundled. Set `PAPILIO_STANDARDS_DIR`
  to the absolute path of a local standards directory containing
  `profiles/papilio/`. Run `papilio add agents codex --dry-run` before
  installing into an existing project. Merge conflicting instructions manually.
- Replace `papilio add tool graphify --agent codex` with
  `papilio add tool graphify`. Tool installation no longer installs skills.
- Before adding cache to a 0.1.x project for the first time, compare
  `platform/config.py`, `platform/discovery.py`, `platform/web.py` and
  `cli/scope.py` with a fresh project of the same layout. Merge missing
  cache bindings before running `papilio add cache`.

### Changes

- Keep cache bindings across platform resets and enable memory caching
  independently of Redis. Check cache configuration with `papilio doctor`.
- Stage dependency and integration edits before applying them and restore
  earlier files if an update fails.
- Add opt-in project instructions from a local Papilio standards checkout with
  `papilio new --agent` and `papilio add agents`. Preview existing projects
  with `--dry-run` and preserve edited files.

## 0.1.2

- Add a `papilio add cache` recipe that configures Memory, Redis or layered caching.
- Bind the selected backend in the generated web and CLI scopes and reuse the
  application Redis client for cache operations and layered invalidation.

## 0.1.1

First PyPI release as `papilio-framework`. Install it with
`pip install papilio-framework` and invoke it with `papilio`.

- Set up the Papilio package and restore its original logo variants.
- Generate a modular project with feature-owned commands and configurable
  native processes. Include FastAPI, optional SQLAlchemy wiring, and
  separately runnable unit, integration and process tests.
- Select modular, layered or MVC starters from the framework CLI.
- Browse package capabilities, merge native dependency extras and add Redis
  wiring with a configuration preview and validation command.
- Scaffold a new app inside an existing modular, layered or MVC project with
  `papilio add app`. Include preview, conflict detection and integration checks.
- Run scoped Ruff and Pyright checks for a project, multiple apps, or layers.
- Preview and restore starter platform files with local backups.
- Install web standards, scenario guides, a layout placement map, and nine targeted skills in
  the selected coding agent's project directories.
- Install optional Graphify and ast-grep CLIs with `papilio add tool`, add
  their Skills to selected agent profiles, and forward native commands
  through `papilio tool`.
- Use Rich for starter and framework CLI output, including installation
  progress, previews, validation errors and startup messages.
