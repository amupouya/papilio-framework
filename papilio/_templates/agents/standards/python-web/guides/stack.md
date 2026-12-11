# Stack choices for async web services

Enable the process roles the project actually uses.

| Responsibility | Default for modular applications |
| --- | --- |
| HTTP | Papilio bootstrap, Dishka, Pydantic v2 public models and Uvicorn. Select enabled module roots in application configuration. Keep routers and providers with their capability and use the installed discovery conventions. |
| Relational data | PostgreSQL, SQLAlchemy 2 async with asyncpg and Alembic. Reuse the installed model-discovery and unit-of-work facilities. Add Redis caching or Elasticsearch search for a concrete capability. |
| Publications and subscriptions | Papilio Tasks Events with the selected broker. Compose a publisher-only process or a subscriber worker from the enabled roots. Supply discovered application providers explicitly to the worker bootstrap. Verify message-scoped injection and shutdown. |
| Jobs and schedules | Papilio Tasks discovers job declarations in the enabled roots. The scheduler submits due jobs to the broker and workers execute them. Keep declarations with their owning capability. |
| Durable handoff | When publication must commit with a database change, use the caller's session and the native transactional outbox with its relay. Select an inbox when the consumer needs durable duplicate detection. Verify crash recovery and observable outcomes for the actual operation. |

## Use native facilities

Use `papilio-workflow` when designing, implementing or reviewing behavior
that depends on Papilio or Papilio Tasks. Check the installed public API, the
project's existing code and the relevant SDK. Reuse verified findings while
the pin and API remain unchanged.

Call the existing operation when it meets the contract. Keep custom code for
business behavior, necessary data or protocol adaptation, and concrete gaps.
For example, wire a subscriber through native discovery and message scope.
Verify discovery, scope, commit, acknowledgement and shutdown for the
capability being used.

## JSON at actual boundaries

- Pass typed objects directly between Python functions. Choose a codec only where bytes or text must be stored or sent.
- Use Pydantic's native validation and encoding for an existing Pydantic contract. Decode JSON directly where possible. Reuse a TypeAdapter for a repeatedly used composite type. Preserve the framework's normal response pipeline on HTTP routes.
- For a plain JSON-ready Redis or wire payload, orjson is a straightforward bytes codec. Its decoder returns ordinary Python values. Validate at the appropriate trust boundary when a typed result is required.
- For frequent typed encoding and decoding, consider msgspec and its reusable encoder and decoder. Compare the same payload and validation obligations before adding it. Keep one owned representation for a given handoff. Preserve Decimal precision, enum values, dates, missing versus null and compatibility with stored data.

JSON references include [Pydantic performance](https://docs.pydantic.dev/latest/concepts/performance/), [orjson](https://github.com/ijl/orjson) and [msgspec](https://msgspec.dev/usage).
