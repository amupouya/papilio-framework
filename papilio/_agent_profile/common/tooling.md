# Shared tools and skills

- Start with the [project commands](../guides/review.md). Use text search
  for names and ast-grep for syntax when available. For relationships or
  affected callers, query an existing Graphify graph when available. Confirm
  edges against current source, DI registrations and process entrypoints.
  Follow those paths directly if no graph is available. Keep credentials
  and runtime data out of indexes and keep generated project graphs private.
- For a failing GitHub Actions check on a pull request, use the installed
  `gh-fix-ci` skill if available. Otherwise inspect the failed job and logs
  with the project's existing tools. Report any access gaps.
- Read a selected skill's instructions before using it. Check installed
  versions and native APIs for behavior such as discovery, scopes,
  transaction commit or shutdown. Keep optional tool installation separate
  from application changes.
