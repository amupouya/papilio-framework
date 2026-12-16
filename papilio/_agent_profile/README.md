# Papilio application guides

Read the [shared workflow](common/workflow.md) and
[Papilio tools and review](guides/review.md) first. Then open every row
that applies to the change. Links here are relative to this file.

Follow the project's decisions and public contracts. Use the placement
in the project instructions for the layout declared in `pyproject.toml`.
Papilio ownership and decision rules take precedence over generic examples.
Preserve existing infrastructure. A guide describing an optional tool or
product convention is never a reason to install or adopt it.

| Work | Read together |
| --- | --- |
| Python code, feature boundaries or refactoring | [Ownership and style](python-web/python.md) and [operation contracts](common/contracts.md) |
| Dependencies, framework APIs or JSON | [Stack choices](python-web/stack.md) and [native contracts](guides/review.md) |
| Models, queries, migrations, pagination, Redis, cache, graphs or vectors | [Data access](python-web/data.md) and [Papilio data tools](guides/data.md) |
| Routes, validation, permissions, responses or batches | [HTTP contracts](python-web/http.md), [operation contracts](common/contracts.md) and [Papilio execution](guides/execution.md) |
| DI, I/O, services, streams, jobs, files or Papilio Tools | [Execution](python-web/execution.md) and [Papilio execution](guides/execution.md) |
| Concurrency, pools, blocking work, serialization or benchmarks | [Python performance](python-common/performance.md) and [execution](python-web/execution.md) |
| Commands, help or terminal output | [CLI contract](common/cli.md) and [Python CLI](python-common/cli.md) |
| Public documentation | [README conventions](common/documentation.md) |
| Code navigation or CI diagnosis | [Tools and skills](common/tooling.md) |
| Tests, verification, migration or delivery | [Verification](common/verification.md) and [web delivery](python-web/delivery.md) |
