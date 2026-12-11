# Async execution, files and jobs

## Resources and pipelines

- Prefer installed, supported async I/O for network and database work. A synchronous helper called from an async function still runs on the event loop. Isolate blocking SDK or file operations using an appropriate bounded thread boundary. Move heavy CPU work to a suitable process or worker. Keep trivial calculations synchronous.
- Process-owned pools and clients follow the real startup and shutdown lifecycle. Inject dependencies through the constructor when lifetimes match. In Papilio, use the installed native request-scoped facility for a short phase that needs scoped dependencies. Preserve keyword-only injection and native discovery. Each concurrently executing DB task needs its own session. An APP service must not retain a borrowed REQUEST object.
- A pipeline belongs in a purpose-named service. Give each phase a short typed function. For example, load the payment details within a request scope, release SQL, call the provider, then persist its result in a fresh short scope. Pass materialized data between phases. A pure transformation needs no scope. Do not retain a connection while awaiting a remote response, streaming a file or building a workbook.
- Inbound callbacks and webhook handlers validate the provider's wire contract and invoke the owning service. Outbound HTTP, gRPC or NATS adapters live in the capability using that transport. Reuse an existing SDK and its lifecycle. Implement only the actual transport. Producer-owned event types belong to the producer within a project. Use the approved versioned Bridge or SDK contract between projects when applicable.

## Single, bulk and durable work

| Caller needs | Execution |
| --- | --- |
| One item | Use or implement the real single operation. Only when the underlying system cannot supply one, call the real bulk operation with one member and validate its outcome. |
| A bounded group | Use or implement native bulk I/O, including set-based SQL and the provider's native bulk API. Correlate results to inputs and respect native limits. |
| A group on a genuinely single-only provider | Let the scheduler execute bounded batches. Use `asyncio.gather` for at most the allowed concurrent single calls in one batch. Respect rate-per-time limits separately. Capture actual per-item outcomes when partial success is possible. Earlier successful side effects survive a sibling's exception. |

Use Papilio Tasks to register the declarations owned by each capability. Keep business outcomes in the service. Verify the broker acknowledgement and failure path for the selected transport.

Distinguish a capacity delay before a call, a definite provider rejection, confirmed acceptance, and an unknown outcome after a call. Investigate affected items separately. Do not repeat confirmed effects. A timeout after sending does not prove that the provider rejected the operation. Choose reconciliation, replay and overlapping-run behavior only when the actual workflow requires it. Use its existing guarantees and identifiers. There is no project-wide scheduler lock or blanket retry rule.

## Durable acceptance and capacity

For a trackable operation, make acceptance recoverable before returning 202. A web-process crash immediately after the response must leave enough durable state for the system to resume tracking the work without a second request from the caller. When both a DB row and a message are required for recovery, commit an outbox entry with the row or use a verified equivalent. Check rollback and crash recovery separately from final completion.

Calculate maximum concurrency across workers and replicas, including SQL pool overflow, provider quotas and blocking-thread capacity. Account for pool wait and external-call deadlines within the caller's time budget. Preserve cancellation when collecting concurrent outcomes. Load-test fallback reads during Redis outages when they can overwhelm the authoritative store.

## Excel, files and access

- An Excel **report/export is event-driven**. The caller requests the report with or without supported filters and receives a way to track it. The worker applies the caller's authorized domain and requested filters to the report's dataset. The export should not acquire the visible page's offset or limit merely because a UI button submitted it.
- The workbook has a summary sheet with complete relevant statistics and properly separated detail/item sheets. Use meaningful sheet names, units and ordered columns. Compute statistics over the same authorized filtered report data. If workbook processing or writing fails, surface a processing error and record the failed outcome. Publish a downloadable artifact only after completion.
- Use bounded reads, file I/O and memory appropriate to the file size. Keep temporary file ownership and cleanup explicit, including cancellation. File uploads/downloads retain their real media contract. Changes to visibility, retention or replacing an existing import period require the project's actual rules. Import replay, replacement and partially valid business data are project-specific.
- For large reports check the writer's memory use through finalization. Bounded SQL pages alone do not bound workbook memory. Use the library's incremental write mode where compatible with the report layout.
- Users with capability permissions request, read and track their own permitted exports and other work through that module. Global job visibility and tracking require the project's technical-management permission. Apply actual access policies and ownership predicates. Hard-coded role names and client-supplied role flags do not authorize a read.
- Preserve native error causes and the context needed to diagnose failed work. Container log collection belongs to deployment.
