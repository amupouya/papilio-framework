# Verify the skills in your agent

Install the profile for your client with `papilio add agents`. Open the
generated project in the agent and use its native skill list. In Codex,
use `/skills` or a `$` mention. In Claude Code, use `/skills` or a
`/papilio-...` invocation. If the CLI prompts for workspace trust,
inspect the project before granting it. When checking updates, review the
actual loaded source path and any personal skill with a matching name.

Check discovery and behavior separately. For a discovery check, confirm
the nine Papilio skills appear in the client's list. For a behavior check,
give the agent a short read-only task and check which guide and installed
API it identifies. Run the same prompt again with an explicit skill
invocation to distinguish selection from workflow quality.

| Read-only test task | Expected guide and decision |
| --- | --- |
| Read an invoice, wait for a remote quote and save the result | `papilio-database` identifies where each session ends and which write needs an atomic transaction. |
| Add filtering to tenant-scoped semantic search | `papilio-vector` finds the feature's vector adapter and applies the tenant filter before top-k. |
| Add facets to a catalog search | `papilio-search` finds the feature's text index and checks the backend's facet and filter schema. |
| Verify a signed webhook and suppress repeat effects | `papilio-security` identifies verification of original bytes and the durable duplicate boundary. |
| Diagnose a slow Redis cache with low hit rate | `papilio-cache` compares the original path, hit and miss costs, and freshness needs. |
| Read a CSV with mixed valid and rejected rows | `papilio-data-tools` keeps stable row positions and typed results. |
| Publish an invoice event reliably after payment | `papilio-workers` identifies commit, outbox, broker and duplicate handling. |
| Traverse relationships or calculate routes on a snapshot | `papilio-graph` identifies whether the operation needs Neo4j or an in-memory algorithm. |
| Return an error for an invalid API request | `papilio-web` uses the project's native error contract and keeps the HTTP status. |
| Add a backend or worker to the project | The [placement map](placement.md) identifies settings, provider, feature code, process entrypoint and tests for the active layout. |

Agent clients and model versions can differ in automatic selection.
Project-local documentation and explicit invocation keep the workflow
reviewable. The installer preserves existing rules and skills, so compare
previously installed files against a fresh install when reviewing upgrades.

[Codex skills](https://learn.chatgpt.com/docs/build-skills)
· [Claude Code skills](https://code.claude.com/docs/en/skills)
· [Agent Skills specification](https://agentskills.io/specification)
