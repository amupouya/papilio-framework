# Verification and delivery

## Verify the affected behavior

Apply the [shared verification rules](../common/verification.md).

Use the project's isolated environment and existing native tooling. Run the configured type and lint checks over the affected scope, including Pyright and Ruff where selected. Resolve all type problems in delivered code. Select relevant tests and affected callers. Start behavior changes with a test that can expose the regression where applicable. Keep unit and isolated integration coverage distinct and mirror the capability owners under the project's test roots. Test real DI, database, broker or file boundaries when claiming they work. Do not infer live-provider behavior from a mock.

Use review to check responsibility boundaries. Add an automated guard when it
catches a recurring regression.

| Affected path | Useful regression check |
| --- | --- |
| Reader | Single uses its actual single path, group cost stays bounded as input size grows, empty collections preserve the parent, order and missing semantics survive mapping. |
| Cache | Check zero SQL on hits where promised, bulk reads for partial misses, no invalidation on rollback and invalidation after the outer commit. |
| Search and HTTP | Check authorization, stable page order, total or next-page semantics and the declared filter scope. Independent options stay stable as hit filters change. Missing optional summaries leave the page readable. |
| Writes and batches | Create/update return the actual public object. Mixed outcomes retain successful data and correlated errors. An all-failed batch uses a non-success status. |
| Jobs and exports | Verify authorized access, the requested dataset, bounded memory through finalization, failure cleanup and download permissions. For tracked work verify acceptance, execution and observable outcome. |

For existing adopters, also test the product's [optional UI contracts](http.md#opt-in-product-conventions)
and [Excel workflow](execution.md#opt-in-excel-workflow) where applicable.
Check the published option order, label coverage or workbook totals against
the authorized dataset as appropriate. For Papilio changes use the
[task-specific review guide](../guides/review.md).

Use performance checks when the actual work identifies a representative route and data shape. Measure the resource implicated in the decision, such as query rows/time, connections, memory, event-loop delay or provider rate. Record limitations. Choose cancellation, concurrency and replay tests for actual effects. Never substitute assumptions about production load for measurements.

## Migration and commits

A documentation default alone requires no migration. For an approved migration, move one coherent responsibility through its actual callers, DI, data path and verification. Inspect working tree, index and project task inventory first. Use previous code and tests to discover real consumers, stored data and wire contracts. Implement the approved new structure and preserve required behavior. Verify relevant forward/backward data compatibility on isolated infrastructure before claiming a migration works.

Inspect the precise diff and staging. When commits are authorized, keep them small and include only verified files within scope. Preserve other sessions' changes, processes and data. Follow the project's agreed publication policy. Keep private instructions, credentials and transient generated state out of application commits. Treat project-owned engineering guides according to the project's delivery policy. Keep public READMEs focused on actual operation.
