# Stack choices for async web services

## Use the resolved stack

Start with the project's configuration, lock or installed distributions,
public exports, nearest working example and a relevant test. Check the actual
API and enabled extras before proposing another integration. Reuse verified
findings while the version and contract remain unchanged. When a package
is unavailable, inspect matching local source or type declarations, keep
examples version-neutral and state what remains unverified. If installed,
`papilio-workflow` can help with this inspection. The checks work without it.

For [Papilio applications](../README.md), prefer the
existing model, repository, session and pagination facilities described in
the [data guide](../guides/data.md). Use native SQLAlchemy
for a specific gap or an explicit project choice and explain the reason
briefly. Keep custom code focused on business behavior and actual conversions.

| Responsibility | Check when selected |
| --- | --- |
| HTTP | Use the configured server, public schemas, validation and error mapping. Keep stable discovery and provider wiring at startup. Verify an actual registered route. |
| Relational data | Keep the chosen database, driver and migration owner. Check model discovery, session lifetime and transaction boundaries. Add caching or search for a concrete need. |
| Publication and consumption | Verify the selected transport's publish path, registration, message scope, acknowledgement and shutdown. Enable only the process roles needed. |
| Jobs and schedules | Check how the selected scheduler submits work and how workers discover declarations, run jobs and surface failures. |
| Durable handoff | When publication must commit with a database change, use the existing transactional outbox and relay or a verified equivalent. Verify recovery and duplicate handling. |

## JSON at actual boundaries

- Pass typed objects directly between Python functions. Choose a codec only where bytes or text must be stored or sent.
- Use Pydantic's native validation and encoding for an existing Pydantic contract. Decode JSON directly where possible. Reuse a TypeAdapter for a repeatedly used composite type. Preserve the framework's normal response pipeline on HTTP routes.
- For a plain JSON-ready Redis or wire payload, an existing orjson integration can produce bytes directly. Its decoder returns ordinary Python values. Validate at the appropriate trust boundary when a typed result is required.
- If the project uses msgspec for frequent typed encoding and decoding, reuse its encoder and decoder. Compare the same payload and validation obligations before adding it. Keep one owned representation for a given handoff. Preserve Decimal precision, enum values, dates, missing versus null and compatibility with stored data.

JSON references include [Pydantic performance](https://docs.pydantic.dev/latest/concepts/performance/), [orjson](https://github.com/ijl/orjson) and [msgspec](https://msgspec.dev/usage).
