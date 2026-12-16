# Async execution, files and jobs

## Resources and pipelines

- Prefer installed, supported async I/O for network and database work. A synchronous helper called from an async function still runs on the event loop. Isolate blocking SDK or file operations using an appropriate bounded thread boundary. Move heavy CPU work to a suitable process or worker. Keep trivial calculations synchronous.
- Process-owned pools and clients follow the real startup and shutdown lifecycle. Inject dependencies through the constructor when lifetimes match. In Papilio, use the installed native request-scoped facility for a short phase that needs scoped dependencies. Preserve keyword-only injection and native discovery. Each concurrently executing DB task needs its own session. An APP service must not retain a borrowed REQUEST object.
- Keep the pipeline in a service named for its purpose. Separate phases when a resource boundary or distinct operation makes the flow easier to follow. For example, load the payment details within a request scope, release SQL, call the provider, then persist its result in a fresh short scope. Pass materialized data between phases. A pure transformation needs no scope. Do not retain a connection while awaiting a remote response, streaming a file or preparing an export.
- Inbound callbacks and webhook handlers validate the provider's wire contract and invoke the owning service. Outbound HTTP, gRPC or NATS adapters live in the capability using that transport. Reuse an existing SDK and its lifecycle. Implement only the actual transport. Producer-owned event types belong to the producer within a project. Use the approved versioned Bridge or SDK contract between projects when applicable.

## Single, bulk and durable work

| Caller needs | Execution |
| --- | --- |
| One item | Use or implement the real single operation. Only when the underlying system cannot supply one, call the real bulk operation with one member and validate its outcome. |
| A bounded group | Use or implement native bulk I/O, including set-based SQL and the provider's native bulk API. Correlate results to inputs and respect native limits. |
| A group on a genuinely single-only provider | Bound in-flight calls and pending input. Use the existing scheduler when the operation already runs as a job. Respect rate-per-time limits separately. Capture actual per-item outcomes when partial success is possible. Earlier successful side effects survive a sibling's exception. |

For projects using Papilio Tasks, register capability-owned declarations with the resolved integration. Keep business outcomes in the service. Verify the broker acknowledgement and failure path for the selected transport.

Distinguish a capacity delay before a call, a definite provider rejection, confirmed acceptance, and an unknown outcome after a call. Investigate affected items separately. Do not repeat confirmed effects. A timeout after sending does not prove that the provider rejected the operation. Choose reconciliation, replay and overlapping-run behavior only when the actual workflow requires it. Use its existing guarantees and identifiers. There is no project-wide scheduler lock or blanket retry rule.

## Durable acceptance and capacity

For a trackable operation, make acceptance recoverable before returning 202. A web-process crash immediately after the response must leave enough durable state for the system to resume tracking the work without a second request from the caller. When both a DB row and a message are required for recovery, commit an outbox entry with the row or use a verified equivalent. Check rollback and crash recovery separately from final completion.

Calculate maximum concurrency across workers and replicas, including SQL pool overflow, provider quotas and blocking-thread capacity. Account for pool wait and external-call deadlines within the caller's time budget. Preserve cancellation when collecting concurrent outcomes. Load-test fallback reads during Redis outages when they can overwhelm the authoritative store.

## Files, exports and access

Use the caller's authorized domain and requested filters. Export the agreed
dataset. Apply the visible page's offset and limit only for a page export.
Preserve the media contract. Check ownership and permissions for requesting,
tracking and downloading results. Broader visibility needs its own authority.
Derive access from trusted context and enforce it on the actual records.

Bound reads, memory and writes through finalization. Start with ordered writes
that the producer awaits. Keep blocking I/O off the event loop. Clean temporary
files on failure and cancellation. Publish completed artifacts only after
successful finalization. Preserve diagnostic causes and report failures.
Follow the project's rules for retention, import replay, replacement and
partially valid data. For Papilio transfers see the
[execution guide](../guides/execution.md).

## Opt-in Excel workflow

Preserve existing adopters' delivery and workbook contracts. Where the product
specifies event-driven Excel reports, durably accept the request, provide a
tracking reference and let the worker record completion or processing failure.
Apply the project's permission for global job tracking when it offers that view.

For workbooks with a summary and separate detail sheets, compute statistics
over the same authorized, filtered dataset as the details. Preserve sheet
names, units and ordered columns. Use incremental writing when compatible and
measure memory through workbook finalization.
