---
name: papilio-graphify
description: Use a local Graphify code index to trace call paths, dependency relationships or the impact of a change across Papilio modules. Use for code navigation when the relevant files are unknown.
---

# Navigate code with Graphify

Run `papilio tool graphify` from the project root. Papilio forwards native
arguments to the local executable and disables its user-scope skill refresh.
Use direct file reads or `rg` for a known symbol or file. For a cross-module
question, reuse the smallest up-to-date Graphify index that covers the
relevant paths. Open the source locations returned by the graph before
relying on a relationship or making an edit.

If no suitable index exists and a graph would help, run:

```sh
papilio tool graphify extract src --code-only --out .papilio/graphs/project
papilio tool graphify query "Where is the web container composed?" \
  --graph .papilio/graphs/project/graphify-out/graph.json --budget 700 --depth 2
```

For one modular app, substitute `src/<package>/apps/<app>` for `src` and
give the output a separate name such as `.papilio/graphs/<app>`. For a
Layered or MVC project, scope the index to the relevant layer, or use
`src/<package>/apps` when following a call across layers. Use a separate
index for `platform/` if the task only concerns startup or providers.

Use `papilio tool graphify path`, `explain`, or `affected` when the symbols
are known. Pass the same `--graph` path to each command. Rerun the same extract
command after a relevant refactor. If the CLI or graph is unavailable, or
the graph lacks the source relationship, continue with targeted source
search. Review configured discovery and Dishka bindings in source for
edges built only at startup.

Keep Graphify output in the project's ignored `.papilio/` directory.
Use local code-only extraction for this workflow. Semantic indexing,
cloud sync and automated repository hooks require an explicit choice.

[Graphify commands and options](https://github.com/Graphify-Labs/graphify)
