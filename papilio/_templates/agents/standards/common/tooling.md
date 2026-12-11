# Shared tools and skills

- Use `graphify` to trace relationships, find ownership across capabilities
  or identify affected callers. Query an existing graph first and confirm
  its edges against current source, composition and entrypoints. Use the
  project's native navigation to verify findings, such as `go list` for Go
  packages or DI registrations for Python applications. Keep credentials and runtime data
  out of indexes and keep generated project graphs private.
- Use `gh-fix-ci` when asked to diagnose or fix a failing GitHub Actions
  check on a pull request.
- Read the installed skill for its workflow. Use profile or project guides
  for technology-specific skills and verification commands. Check the
  project's installed version and native API for the behavior in question,
  such as discovery, scopes, transaction commit or shutdown.
