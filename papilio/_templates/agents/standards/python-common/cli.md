# Python commands and terminal interfaces

Apply the [shared CLI contract](../common/cli.md). Use `argparse` for a small
command or the project's existing Click or Typer integration when real
subcommands and completion justify it. Use Rich for human-readable tables,
progress and Markdown where useful. Use Textual for a genuinely interactive
terminal interface. Treat UI dependencies as optional when the importable API
has no UI.

Expose an installed command through `[project.scripts]` when it is a public
entrypoint. Let it call the same typed operation available to Python callers.
Exercise the installed command with plain redirected output and machine
output. Test color and progress separately from the result payload.

[argparse](https://docs.python.org/3/library/argparse.html) · [Typer](https://typer.tiangolo.com/) · [Rich](https://rich.readthedocs.io/en/stable/console.html) · [Textual](https://textual.textualize.io/) · [PyPA entry points](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#creating-executable-scripts)
