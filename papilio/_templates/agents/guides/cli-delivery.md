# Operator CLI, logs and delivery

## Keep human output and automation compatible

Use the project's existing Typer commands and exit codes. Use Papilio CLI
`Terminal` and `table` for interactive output, `Terminal.json()` for
a machine-readable response, and `Terminal.message()` for diagnostics.
Keep machine output on stdout and progress and diagnostics on stderr.
Use `show_banner()` at interactive startup and configure `log_handler()`
through the existing logging owner. Centralize log formatting instead of
formatting each event twice.

For a migration, import or catch-up command, invoke the same typed
application service as the API or worker. Use `cli/scope.py` to open a
request scope for the command, and keep each transaction limited to its
database phase. Test both human and structured output, the exit code for
failure, and operation in a non-interactive shell.

## Prepare a release notification

Papilio Relay is a CI integration. Use its native GitHub Action after a
release is published. Configure destination and credentials via the
workflow's variables and secrets. Keep the notification step independent
of application startup, select a single notification route for each
release, and review duplicate behavior before retrying an ambiguous send.

Use the documented `prepare` command with a local event fixture to preview
format and links. Keep PR notifications separate from workflows that execute
pull request code. Verify jobs with pre-composed release data or in the
project's authorized test destination.

[Papilio CLI toolkit](https://github.com/amupouya/papilio-cli/blob/main/docs/README.md)
· [Papilio Relay](https://github.com/amupouya/papilio-relay)
