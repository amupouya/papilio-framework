# Choose a Papilio integration

Run `papilio list` and `papilio list GROUP` to see capabilities and
whether they are bundled, dependencies, or recipes that also add wiring.
Preview file changes with `papilio add ... --dry-run`. Check the project's
installed provider, defaults and lifecycle before consuming a capability.

| Need | Package and boundary |
| --- | --- |
| HTTP routing, inputs, responses, errors, pagination or rate limits | Papilio API and the selected FastAPI or Litestar integration. |
| Settings, startup discovery, mapping, validation or in-process work | Papilio Tools. Discovery lives at startup. Choose extras for process, Numeric or Wings where needed. |
| SQL repositories, sessions and migrations | Papilio DB with the installed ORM and backend. Keep the commit at the business boundary. |
| Redis/Valkey client, atomic algorithms or typed data structures | Papilio Redis. Borrow one app-scoped client where the native provider supports it. |
| Memory, Redis or layered cache | Papilio Cache. Choose memory for process-local data and Redis when workers need shared cache state. |
| Keyword search, facets or autocomplete | [Papilio Search](search-vector.md) with Elasticsearch or Typesense. |
| Embeddings, semantic retrieval or RAG | [Papilio Vector](vector.md) with Qdrant or Chroma. |
| Graph persistence, traversals or algorithms | [Papilio Graph](graph.md) with the matching native backend. |
| Workers, schedules or delivery of events | Papilio Tasks with the selected Taskiq, FastStream or Celery broker. Verify which process owns execution and acknowledgement. |
| Passwords, tokens, signatures or cryptography | Papilio Security and the exact installed extra. Keep authorization at the owning boundary and secrets in configuration sources. |
| Spreadsheet, CSV, TSV or JSONL input and output | Papilio Tabular. Validate public input at the boundary and bound blocking work in async applications. |
| Language and calendar behavior | Papilio Locale. Keep locale selection at the caller boundary. |
| Terminal output and logs | Papilio CLI. Keep each project's own native commands and use the shared Rich tools for presentation. |

For a new integration, record the caller, selected backend, typed settings,
dependency scope, external I/O and how the resource closes. Add explicit
defaults and public example settings. Follow the [placement map](placement.md)
for wiring. Verify with a real backend when the claim depends on persistence,
network behavior, transactions or delivery.
