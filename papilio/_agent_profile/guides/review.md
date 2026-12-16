# Choose tools and verify the change

## Find the actual API

Run commands from the project root. Use the project's interpreter for all
Python examples. Compare `pyproject.toml`, the lock if present and installed
versions. Inspect a public import, its signature and one real caller before
introducing a helper. For example, on a FastAPI starter with SQLAlchemy:

```bash
python -m pip show papilio-api papilio-db papilio-tools
python - <<'PY'
from inspect import signature

from papilio_api.fastapi.pagination import page_result

print(signature(page_result))
PY
```

Check optional extras and the module path when imports fail. If the package
is absent, use matching source or type declarations and report the gap.
Do not invent an API or change pins to make an example work.

## Use the right command

The `papilio` executable comes from `papilio-framework`. It can live outside
the application environment. Check `papilio --version` and the relevant
`--help`. Installing the application alone may leave this command unavailable.

| Task | Start with | What to check |
| --- | --- | --- |
| Add a feature | `papilio add app billing --dry-run` | Substitute the feature name. Review the paths and conflicts, then omit `--dry-run` to apply the requested change. |
| Discover an integration | `papilio list`, then e.g. `papilio list cache` | A recipe can add wiring. A dependency only changes requirements. Bundled features already ship with the starter's dependencies. |
| Check a feature | `papilio check --app health` | Replace `health`. This runs Ruff and Pyright. Use `--python` for a project interpreter outside the default `.venv`. |
| Verify behavior | `python -m pytest tests/integration` | Start with affected tests. Include runtime tests when startup or shutdown changes. |

Without the framework CLI, use the manifest, adjacent feature and registered
providers. Run the available project checks directly. Never claim a preview
was applied or a configuration check exercised a live backend.

## Select only what the task needs

Look for an existing operation, configured integration and public import
before adding dependencies. Use `papilio list GROUP` to check the available
options. Treat the following previews as alternatives. Skip installation
when the resolved packages already provide the required behavior.

| Need | Preview or inspect | Decision |
| --- | --- | --- |
| Python utilities | `papilio list tools` | See the execution guide for each module. Select individual extras such as `papilio add tools numeric --dry-run`. Avoid `tools all` for one operation. |
| Redis or Valkey state | `papilio add redis --dry-run` | The default client recipe wires a provider. Use `papilio add redis models --dry-run` for typed JSON support alone. |
| Cache repeated reads | `papilio add cache --dry-run` | The recipe starts with memory. To share entries, also wire Redis and configure `cache.backend` as `redis` or `layered`. Selecting `papilio add cache redis` alone only declares an extra. |
| Graph analysis | `papilio add graph algo --dry-run` | Select `neo4j` or `neo4j-dishka` for a persistent Neo4j integration. Choose `neo4j-spatial` only for spatial properties. |
| Vector queries | `papilio add vector qdrant --dry-run` | Use `chroma` for a Chroma deployment. Add `dishka` alongside the chosen adapter only for its providers. |
| Other application work | `papilio list` | Choose `api` for HTTP, `db` for relational data, `search` for indexed text, `tasks` for workers and brokers, `security` for cryptography or credentials, `tabular` for file exchange, `locale` for localization and `cli` for terminal output. Check the actual integration before selecting extras. |

Review the diff, install any changed dependencies in the project environment
and recheck the import. For dependency-only choices, verify the project owns
the required wiring. Test the affected operation, including the relevant
failure or empty result. Explain any missing native behavior that justified
a new implementation. Keep optional backends off unrelated code paths.

## Navigate code

Use `rg -n 'create_app' src tests` for text. For syntax patterns or
relationships, check the project tools with `papilio tool ast-grep --help`
and `papilio tool graphify --help`. They run from `.papilio/tools/`.
If absent, use source search and inspect callers and registrations directly.
Tool installation changes the manifest and downloads packages. Only when
requested, preview with `papilio add tool graphify ast-grep --dry-run` and
install the needed tools by omitting `--dry-run`.

- To find calls, run `papilio tool ast-grep run --lang python --pattern 'create_app($$$ARGS)' src tests`.
- For relationships, reuse an existing graph with
  `papilio tool graphify explain create_app --graph .papilio/graphs/project/graphify-out/graph.json`.
  Verify edges against current source and DI registrations.
- When a graph is useful and missing or stale, index only relevant source
  with `papilio tool graphify extract src --code-only --out .papilio/graphs/project`.
  Keep indexes private and exclude secrets, configuration and runtime data.

## Python review

Import public definitions from their owning modules. Keep package initializers
empty or limited to a docstring. Type inputs, outputs and callbacks. Resolve
dynamic SDK values at the adapter and justify casts with checked invariants.
Use ordinary functions for stateless work. Follow established Protocol names.
Name intermediate calls when they hide I/O, evaluation order or meaning.
Preserve short-circuiting, cancellation and transaction boundaries. Prefer
a coherent helper over chains of forwarding methods. For complex branches
review `python -m ruff check --select C901 src` with the project's threshold
(Ruff defaults to 10). Inspect new complexity in the affected functions.

## Review the changed behavior

Choose the smallest checks that can expose regressions in the affected path.
Start with a real caller, a nearby working example and a relevant test.

- **Imports and wiring.** Verify public imports against resolved packages.
  Check feature boundaries, exposed types and discovery in the selected
  layout. Exercise the affected route, command or worker through its actual
  registration.
- **Data.** Count repository calls and SQL statements separately. Compare
  small and larger pages for N+1 reads. Check authorization, duplicate joins,
  tied ordering, empty and out-of-range pages. Check exact totals or a trimmed
  extra row according to the contract. Verify zero SQL on promised cache hits,
  bulk misses, rollback and invalidation after commit when relevant.
- **Failure paths.** Pick the costly failure for this change. For streaming,
  slow the writer, check ordering and memory, then fail or cancel mid-write
  and check cleanup. For durable work, exercise the relevant crash window,
  duplicate delivery or ambiguous timeout. Verify release of owned resources.
- **Project checks.** Run the project's relevant existing tests, formatter,
  lint and type checks with its configured tools. Inspect the final diff for
  unrelated changes and accidental migrations.

Report the commands actually run, outcomes, skips, limitations and anything
unverified. Distinguish isolated tests from real backend checks. Claim a
throughput improvement only after comparing equivalent workloads, concurrency,
data and success guarantees with measured results.
