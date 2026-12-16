# Papilio application

Write code and engineering docs in English. Discuss consequential decisions
with the owner in Persian. Preserve project conventions, public contracts,
stored data, database and layout. New defaults alone never justify migration.

## Start at the project root

Resolve paths from the project root, even from `.github/`. See `[tool.papilio]`
in `pyproject.toml` for package and layout. Inspect the affected code, nearest
example and a relevant test. Before editing, read
`docs/engineering/papilio/README.md` and every guide it selects for the task.

- Python, CLI, tool selection and checks — `docs/engineering/papilio/guides/review.md`
- DB, pagination, coordination (papilio-redis), repeated reads (papilio-cache),
  graph paths (papilio-graph) and similarity (papilio-vector) —
  `docs/engineering/papilio/guides/data.md`
- Mapping, batches, settings, CPU and I/O (papilio-tools), HTTP, validation,
  DI, workers and streaming — `docs/engineering/papilio/guides/execution.md`

Check installed versions, extras, imports and signatures. Reuse matching
native operations. Keep simple Python where sufficient. Add dependencies
only for capabilities the task needs.

Explore with `papilio list` and `papilio list tools`. Preview a feature with
`papilio add app billing --dry-run`. Use `papilio doctor` for configuration,
`papilio check` for Ruff and Pyright and `python -m pytest` for behavior.
Report checks and gaps. Use text search for names, ast-grep for syntax and
Graphify for code relationships when available.

## Decide before expanding scope

Resolve routine reversible choices locally instead of using a confidence
threshold. If a small change starts to need a queue, dependency, cross-app
link, second source of truth or chain of special cases, pause that part.
Recheck the premise, try the simpler existing mechanism and remove speculative
work. If a choice still affects data meaning, public behavior, ownership,
durability or material cost, ask one focused question with a recommendation
and trade-off. Continue independent work.

## Implementation

Prefer applicable Papilio models, repositories, sessions and pagination.
Use native SQLAlchemy for a concrete gap or explicit project choice and
explain why. Reuse existing integrations. Call another feature only for a
real use case through its public contract and public types. Group services
by purpose, then dependencies. Inject only what the operation needs.

Name nontrivial transformations and useful I/O results. Allow clear direct
returns, including `return await`. Extract coherent work, real reuse or a
difficult branch. Keep short flows together. Document non-obvious behavior.

For numbered search, pass filters, one-based `page` and bounded `per_page`
to one logical repository operation. Derive offset once at the data boundary.
Page unique authorized matches in stable order with a unique tie-breaker.
For an exact total, count the same filtered set even on empty pages. For
`has_next` alone, fetch up to one extra hit and trim it. Keep HTTP conversion
at the edge.
