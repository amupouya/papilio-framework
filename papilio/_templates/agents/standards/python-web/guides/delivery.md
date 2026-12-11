# Verification and delivery

## Verify the affected behavior

Apply the [shared verification rules](../../common/verification.md).

Use the project's isolated environment and existing native tooling. Type-check the affected project scope with its configured Pyright and run configured Ruff checks. Resolve all type problems in delivered code. Select relevant tests and affected callers. Start behavior changes with a test that can expose the regression where applicable. Keep unit and isolated integration coverage distinct and mirror the capability owners under the project's test roots. Test real DI, database, broker or file boundaries when claiming they work. Do not infer live-provider behavior from a mock.

Use review to check responsibility boundaries. Add an automated guard when it
catches a recurring regression.

| Affected path | Useful regression check |
| --- | --- |
| Reader | Single uses its actual single path, group cost stays bounded as input size grows, empty collections preserve the parent, order and missing semantics survive mapping. |
| Cache | All-hit avoids SQL, partial hit reads misses in bulk, rollback preserves valid cache, committed mutation invalidates the affected keys. |
| Search and HTTP | Changing a user filter changes hits while authorized options remain stable. Browse continues after the five suggestions and text lookup still finds a suggested option. Twelve page references can yield twelve summaries. A missing display reference leaves the page readable. |
| Writes and batches | Create/update return the actual public object. Mixed outcomes retain successful data and correlated errors. An all-failed batch uses a non-success status. |
| Jobs and Excel | Track an authorized request through acceptance, execution and observable outcome. Validate summary statistics and detail sheets for the filtered result, processing failures, download permissions and global job permissions. |

Use performance checks when the actual work identifies a representative route and data shape. Measure the resource implicated in the decision, such as query rows/time, connections, memory, event-loop delay or provider rate. Record limitations. Choose cancellation, concurrency and replay tests for actual effects. Never substitute assumptions about production load for measurements.

## Migration and commits

When implementation is requested, migrate one coherent responsibility through its actual callers, DI, data path and verification. Inspect working tree, index and project task inventory first. Use previous code and tests to discover real consumers, stored data and wire contracts. Implement the approved new structure and preserve required behavior. Verify relevant forward/backward data compatibility on isolated infrastructure before claiming a migration works.

Inspect the precise diff and staging. Make small commits with explicit owned files for verified deliverables within scope. Preserve other sessions' changes, processes and data. Follow the project's agreed publication policy. Keep private instructions, credentials and generated state out of application commits. Keep public READMEs focused on actual operation.
