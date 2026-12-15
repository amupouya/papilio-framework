# Changelog

## Unreleased

- Keep cache bindings across platform resets and enable memory caching
  independently of Redis. Check cache configuration with `papilio doctor`.
- Stage dependency and integration edits before applying them and restore
  earlier files if an update fails.
- Add opt-in project instructions from a local Papilio standards checkout with
  `papilio new --agent` and `papilio add agents`. Preview existing projects
  with `--dry-run` and preserve edited files.
- Remove bundled agent guides and skills and the `--agent` option for tool
  installation. Install Graphify and ast-grep with `papilio add tool graphify ast-grep`.

## 0.1.2

- Add a `papilio add cache` recipe that configures Memory, Redis or layered caching.
- Bind the selected backend in the generated web and CLI scopes and reuse the
  application Redis client for cache operations and layered invalidation.

## 0.1.1

First PyPI release as `papilio-framework`. Install it with
`pip install papilio-framework` and invoke it with `papilio`.

- Set up the Papilio package and restore its original logo variants.
- Generate a modular project with feature-owned commands and configurable
  native processes. Include FastAPI, optional SQLAlchemy wiring, and
  separately runnable unit, integration and process tests.
- Select modular, layered or MVC starters from the framework CLI.
- Browse package capabilities, merge native dependency extras and add Redis
  wiring with a configuration preview and validation command.
- Scaffold a new app inside an existing modular, layered or MVC project with
  `papilio add app`. Include preview, conflict detection and integration checks.
- Run scoped Ruff and Pyright checks for a project, multiple apps, or layers.
- Preview and restore starter platform files with local backups.
- Install web standards, scenario guides, a layout placement map, and nine targeted skills in
  the selected coding agent's project directories.
- Install optional Graphify and ast-grep CLIs with `papilio add tool`, add
  their Skills to selected agent profiles, and forward native commands
  through `papilio tool`.
- Use Rich for starter and framework CLI output, including installation
  progress, previews, validation errors and startup messages.
