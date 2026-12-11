# Papilio web project guides

Start with the [Python web standards](../standards/python-web/AGENTS.md).
The project owns its business rules and installed versions.

| Change | Guide |
| --- | --- |
| Decide where an adapter, setting, provider, process or test belongs | [Placement across Modular, Layered and MVC](placement.md) |
| App, layer, route, or provider | [Project layout and startup](project.md) |
| Routes, files, pagination and single/batch responses | [HTTP endpoints](http.md) |
| Sign-in, JWT, refresh rotation, webhooks and MFA | [Security scenarios](security.md) |
| Catalog search, facets and reindexing | [Text search](search-vector.md) |
| Embeddings, semantic retrieval, RAG and tenant filters | [Papilio Vector](vector.md) |
| Relationships, Cypher, graph snapshots and algorithms | [Graph scenarios](graph.md) |
| Cache invalidation, Redis quotas and deduplication | [Cache and Redis](cache-redis.md) |
| Worker selection, schedules, retries and outbox | [Workers and delivery](workers.md) |
| Settings, validation, CSV/Excel and localization | [Tools, files and locale](tools-files-locale.md) |
| Tool selection, latency and throughput | [Performance decisions](performance.md) |
| DB queries, transactions, migrations, or slow external work | [Database sessions](database.md) |
| Selecting a package or integration | [Papilio ecosystem](ecosystem.md) |
| Scoped checks, tests, or platform recovery | [Checks and recovery](verification.md) |
| Operator output, logging or release notifications | [CLI and delivery](cli-delivery.md) |
| Installation and skill selection in an agent client | [Agent verification](agent-checks.md) |

Use the installed distribution contract for the version in the project's
manifest or lockfile. Package examples from a different release can describe
different types or lifecycle behavior.

[Upstream documentation for each Papilio package](sources.md)
