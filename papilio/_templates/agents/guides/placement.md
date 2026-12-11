# Where to add a capability

Paths under `apps/`, `platform/`, and `cli/` are relative to
`src/<package>/`. Substitute your feature for `<feature>`.
`papilio add app <feature> --dry-run` shows the files generated for your
layout. Use the same ownership when extending a feature.

| What you are adding | Modular | Layered | MVC |
| --- | --- | --- | --- |
| HTTP router and transport DTOs | `apps/<feature>/api/public.py` | `apps/api/<feature>.py` | `apps/controllers/<feature>.py` |
| Feature contracts and ports | `apps/<feature>/contracts/services.py` | `apps/contracts/<feature>.py` | `apps/contracts/<feature>.py` |
| Domain data or MVC models | `apps/<feature>/domain/data.py` | `apps/domain/<feature>/data.py` | `apps/models/<feature>.py` |
| Use cases, policies, and orchestration | `apps/<feature>/services/read.py` | `apps/services/<feature>.py` | `apps/services/<feature>.py` |
| Feature DI bindings | `apps/<feature>/providers.py` | `apps/providers/<feature>.py` | `apps/providers/<feature>.py` |
| Feature command | `apps/<feature>/cli.py` | `apps/cli/<feature>.py` | `apps/cli/<feature>.py` |
| View and presentation mapping | In the owning transport package | In the owning transport layer | `apps/views/<feature>.py` |
| External adapter | `apps/<feature>/infra/<adapter>.py` | `apps/infra/<feature>/<adapter>.py` | `apps/infra/<feature>/<adapter>.py` |
| Task or consumer definition | `apps/<feature>/tasks/<job>.py` | `apps/tasks/<feature>/<job>.py` | `apps/tasks/<feature>/<job>.py` |

The adapter and task paths describe where to add files when the feature
needs them. Smaller features can keep related declarations in one file.
Use `infra/` for persistence details, queries and I/O; use `services/`
for business decisions that use those adapters. In MVC, keep ORM model
declarations under `models/` and put repository operations under `infra/`.

## Application and process wiring

| Responsibility | Location and contract |
| --- | --- |
| Application configuration | Add typed sections to `platform/config.py`. Put safe defaults or placeholders in root `config.example.yml`; use local `config.yml` or environment variables for deployment values. |
| Shared app-scoped resources | Use `platform/integrations/<adapter>.py` for the config-driven integration. The starter loads a `provider(config)` factory from each integration module via `platform/providers.py`. Return the package's native Dishka provider or supply a Dishka resource with the native lifecycle. |
| Feature DI | Declare the feature's `Provider` instance in its provider module. Wire services and adapters there. Keep request/job scope dependencies within the owning process. |
| HTTP startup and lifespan | `platform/web.py` composes the web app and its async container. If selecting another web backend, adapt that process assembly to its native router and DI contracts. |
| Worker, scheduler, and consumer startup | Give each required role a named command in `cli/Procfile` and select defaults in `run.processes`. Use the broker's native worker and scheduler commands. If a role needs project-level assembly, put its startup module in `platform/` and point the command there. |
| CLI entrypoint | `app.py` delegates to `cli/`. Keep feature command definitions under `apps/` and use Papilio CLI for terminal output. |
| Startup discovery | `platform/discovery.py` uses Papilio Tools with the configured `discovery.roots` and section names. The starter discovers web routers, feature providers and CLI commands. Configure model, index or task discovery with the selected tool's own startup or deployment entrypoint. |
| Release notifications | Keep optional Relay configuration in the owning CI workflow under `.github/workflows/`. |

Check `papilio list <group>` and preview `papilio add ... --dry-run` before
adding an integration. A dependency entry adds requirements. A recipe
such as `papilio add redis` also provides generated settings and wiring.
Review the preview to see which files your integration needs you to add.

## Feature ownership by package

In the table, `infra/`, `contracts/`, `services/`, and `tasks/` mean
their equivalents in the selected layout above.

| Need | Put feature code here | Compose or verify here |
| --- | --- | --- |
| Papilio API routes, responses, errors and rate limits | Route and DTOs at the HTTP boundary; quota selection at the owning route | `platform/web.py` for web-wide middleware or handler setup; integration tests for HTTP status, envelope and route policy |
| Papilio DB models, repositories and transactions | `infra/db.py` or `infra/db/` for repositories and ORM models; MVC ORM models under `models/`; service owns the transaction boundary | Engine or ORM context in platform; migration files in the native tool's configured directory; integration tests with the selected dialect when dialect behavior matters |
| Papilio Redis/Valkey stores, scripts and algorithms | `infra/redis.py` for typed stores, key conventions and algorithm calls | Shared client in platform; integration tests for expiry, atomic operations, or cross-worker state |
| Papilio Cache policies | `infra/cache.py` for keys or store binding; owning service for freshness and invalidation | Platform for shared cache backends; tests for hits, misses and invalidation |
| Papilio Search text index and projection | `infra/search.py` for Elasticsearch or Typesense declarations and queries; service for projection policy | Platform for the client; release/deploy command for reindexing; query and filter integration tests |
| Papilio Vector embeddings and semantic retrieval | `contracts/retrieval.py` for the feature's port, `services/retrieval.py` for use cases, `infra/vector.py` for collection, payload and query, `infra/embeddings.py` if a separate embedding adapter is needed | Platform for shared clients; deployment for collection changes; test tenant filtering, document replacement and embedding compatibility |
| Papilio Graph persistence and algorithms | `infra/graph.py` for Neo4j or loading a snapshot; service or domain for feature graph decisions | Platform for a shared driver; unit-test in-memory algorithms and integration-test native graph queries |
| Papilio Security credentials, tokens and signatures | HTTP boundary for incoming credentials/signatures; owning service for authorization; `infra/security.py` for reusable feature adapters | Platform for shared config and key providers; test rejected credentials, rotation and authorization |
| Papilio Tasks jobs, events, consumers and schedules | `tasks/` for declarations; `contracts/` for job/event payloads; service for business behavior | Configure worker or scheduler process in `cli/Procfile`; check native registration, acknowledgement, retries and duplicate delivery |
| Papilio Tabular import/export | `infra/tabular.py` for file schemas and typed readers/writers; service for import/export decisions | HTTP or CLI for file ownership; test malformed input, partial input and representative exports |
| Papilio Locale formatting and calendar conversion | Presenter or HTTP boundary for rendering; service/domain for business calendar rules | Locale defaults in config where shared; test with the locale, timezone and calendar concerned |
| Papilio Tools mapping, validation, sequences, numeric and async execution | Boundary for data validation and mapping; service for native helpers and execution decisions | Keep Settings and discovery in platform; reuse the thread/process APIs where execution moves outside the event loop |
| Papilio CLI and Relay | Feature CLI for operator commands and output; CI workflow for external notifications | CLI integration tests for commands; check workflow configuration in CI |

Open the relevant [package scenario](README.md) for adapter selection,
resource scope, native contracts and edge cases. Verify placement by
checking the discovered declaration and exercising its real entrypoint.
Use `tests/unit/` for pure behavior, `tests/integration/` for assembled
wiring and backend contracts, and `tests/runtime/` for process startup
and shutdown. Follow the [checks guide](verification.md) for scope.
