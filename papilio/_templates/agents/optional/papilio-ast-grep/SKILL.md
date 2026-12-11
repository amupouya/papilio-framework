---
name: papilio-ast-grep
description: Use ast-grep to outline code or find syntax patterns such as decorators, client calls and imports in the selected Papilio app or layer.
---

# Inspect code with ast-grep

Run `papilio tool ast-grep` from the project root with the native arguments.
Start with `outline` to see the imports and declarations in a known file.
Use `run` for a structural pattern across files.

```sh
papilio tool ast-grep outline src/<package>/platform/web.py
papilio tool ast-grep run --lang python --pattern 'await $EXPR' src/<package>/apps
```

Replace `<package>` with the package directory under `src/`. Narrow the
path to the affected app or layer. Quote the pattern so the shell preserves
metavariables such as `$EXPR`. Check the returned locations in source before
editing. Use `scan` if the project already has ast-grep rules. For literal
text, use `rg` if available. For cross-module relationships, use the existing
Graphify index if that tool is enabled.

[ast-grep outline](https://ast-grep.github.io/guide/outline-code)
· [ast-grep CLI](https://ast-grep.github.io/reference/cli.html)
