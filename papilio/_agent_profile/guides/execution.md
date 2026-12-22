# Execution and resource ownership

## Papilio Tools by workload

Use `papilio list tools` to identify a candidate. Check the installed
`papilio_tools` module, inputs and return type. Catalog names can differ
from imports. The starter already uses settings and discovery. Keep the
existing providers and inspect which extras are present.

| Need | Use when it fits |
| --- | --- |
| Discover files or registrations | In `papilio_tools.discovery`, use `find_named` for files, `from_path` for paths or module names, `load_modules` to import and `classes` or `objects` to select declarations. Resolve once at startup. |
| Load typed settings | Extend the existing `Config`. Check `Settings` and `SettingsConfigDict` in `papilio_tools.settings`, plus `papilio_tools.settings.dishka.SettingsProvider` for a shared snapshot. Keep YAML and environment precedence intact. Inject just the value needed. |
| Convert repeated shapes | Prepare `mapper.to(Target, ...)` from `papilio_tools.mapper` once for a real mapping. Reuse the callable. Pass compatible typed values through unchanged. |
| Validate or reconcile batches | In `papilio_tools.validators`, check `validate` and `ensure` for individual constraints, `validate_each` for rows and `match_batch` for loaded rows by request key. Use `deduplicate=False` when every request position matters. Keep database lookups batched. |
| Iterate in bounded groups | Use `papilio_tools.seq` for lazy transforms, `chunk`, `unique`, `windowed` or `merge_sorted`. Keep streams inside the lifetime of their source. A plain loop is fine for one simple pass. |
| Group or join loaded objects | Use `papilio_tools.wings.query` on bounded in-memory data. Check `wings.prepare` for repeated key selection. Leave database filtering and joins at the data boundary. The base package handles objects. The optional `wings` wheel accelerates compatible 64-bit integer buffers. |
| Compute on numeric buffers | Check `papilio_tools.numeric` for typed one-dimensional arrays, reductions, dot products and statistics. Preview `papilio add tools numeric --dry-run` only if needed. Verify dtype, overflow behavior and wheel support. |

### Choose an execution boundary

Use native async APIs directly. For blocking I/O, import `thread` from
`papilio_tools.asyncio`. Pass the callable and its arguments separately,
as in `await thread.run(path.read_bytes)`. Use `thread.pool` and
`thread.run_in` for dedicated capacity. For independent batches,
`thread.imap(fn, items, limit=8)` yields in order by bounded windows.
Choose a limit from the workload. Cancelling the await may leave work running.

For CPU-heavy Python, check `from papilio_tools.asyncio import process`.
The base package includes `process.pool` and `await process.run(pool, fn, arg)`.
Reuse the pool and pass importable functions and picklable values. The
`process` extra enables `process.isolated` when abrupt cancellation is safe.
For durable jobs, inspect the existing Papilio Tasks integration and broker.
Check `papilio list tasks` and preview a matching worker, for example
`papilio add tasks taskiq --broker redis --dry-run`. Use a native feature
router and run the worker separately. Memory transports are process-local.

In generated Celery workers, check the health handler and the installed
`celery_runtime.py`. For async dependencies use `@router.task()` above
`@async_task` and annotate injected services with `FromDishka`. Keep task
arguments serializable. Reuse the worker loop, allow failures to propagate
and keep request resources local to one invocation. Verify cleanup on
exceptions and shutdown. Synchronous tasks keep their native decorator.

## HTTP and injection

Follow the generated health route and check the installed adapter. For FastAPI,
inspect `Router`, `BaseIn` and `BaseQry` in `papilio_api.fastapi`, plus
`DishkaRoute` and `FromDishka` in `papilio_api.fastapi.dependencies.dishka`.
Reuse the project's response schema and registered error handlers.

Derive identity and permissions from trusted context. Enforce the authorized
scope in the data operation. Validate transport input once, keep business
checks in the service and render only public fields. Preserve omitted values
versus explicit null on PATCH and keep false, zero and empty values distinct.
Check real status codes, error locations and the established response shape.
Bound collections. Return the actual created or updated object where promised.
Test both an allowed request and a denied one through the registered route.

## Optional clients and quotas

Check `papilio list integration` and the selected providers in
`platform/installed.py`. Customize the individual adapters. Inject an existing
aiohttp session, HTTPX client or gRPC channel. Choose one suitable client for
the protocol. Size pools per process and account for replicas. Bound HTTPX
pool waits with `pool_timeout`. In aiohttp, `connect_timeout` also covers
the queue. Size Celery's broker pool and its acquisition timeout independently.
For HTTP quotas, preview `papilio add ratelimit` for local state
or `papilio add ratelimit redis` for a shared quota. Check the trusted client
address and test 429 responses across the intended workers.

For aiogram, inject `Bot` for one configured token or `BotFactory` for
runtime tokens. Authorize the tenant and platform before resolving secrets.
Keep secrets out of logs, fixtures and generated files. Use one poller per
Telegram token or authenticate incoming webhooks. Verify Bale methods and
update formats independently. Test with synthetic updates and no network.

## Feature placement

For modular projects, keep each app under `apps/<app>/`. Within every section,
group code by capability, for example `domain/products.py`, `services/products.py`,
`api/products.py` and `cli/products.py`. The app uses `providers.py` for bindings by default.
Domain records,
related types, errors and domain contracts share the feature's domain module.
Preserve the boundary between domain definitions, I/O and transport handlers.
Create only the sections needed. A growing feature module can become a package.

Task declarations use `stream/<feature>.py`, `taskiq/<feature>.py` or
`celery/<feature>.py` inside the app. Keep each native `router` with its feature.
Bot handlers use `bot/<feature>.py`. Use the generated health modules as runnable examples.
Discovery and process composition remain in the application package's platform
and root CLI. Check the project's selected layout before moving files.

## Scope and wiring

Check the installed provider, worker and transport APIs and the nearest
working registration. Keep handler declarations with their feature. Resolve
stable discovery and DI bindings at startup. Inject only the dependencies
needed for the operation. A process-scoped object cannot retain a borrowed
request or message resource. Finish database work in a short scope before
waiting on a remote service or a long transfer. Give concurrent DB work
separate sessions. Close owned resources on startup failure, cancellation
and shutdown.

## Streaming to a slow destination

Start with one ordered loop. Read a bounded chunk, await its write, then
read the next chunk. The writer sets the pace. Use supported async I/O or
run blocking writes and finalization off the event loop with bounded capacity.
Verify that cancellation waits for any outstanding write before deleting a
partial file. Publish a completed file only after finalization succeeds.

Measure producer stalls, write latency, memory and event-loop delay before
introducing a queue. When overlap solves a measured problem, bound buffered
bytes per transfer and across concurrent transfers. Include in-flight chunks
and writer buffers. Apply backpressure when capacity is full. Use one writer
per destination to preserve order. On error or cancellation,
cancel both producer and writer, unblock waits, await cleanup, remove temporary
files and propagate the failure. Keep individual chunks out of the broker.

## Completion and durability

Clarify whether persistence must finish before the response, survive a client
disconnect or also survive a process crash. Await promised completion. Choose
background work only when its lifetime and visible status meet that contract.
A detached in-process task alone cannot guarantee crash recovery.

For durable acceptance, persist enough state to resume before acknowledging
the request. When a write and publication must commit together, use the
existing transactional outbox or a verified equivalent. Keep stable message
identities. Verify rollback, relay recovery, broker acknowledgement and
duplicate handling at the effect boundary.

Distinguish a definite rejection from an unknown outcome after a timeout.
Retry only safe or idempotent work, or reconcile first. Preserve confirmed
successful effects. Bound attempts, concurrency and rates across replicas
according to the selected transport and downstream limits.
