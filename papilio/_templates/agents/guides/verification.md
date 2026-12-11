# Checks and platform recovery

Use the project's Python environment. Install the generated development
group with `python -m pip install --group dev -e .`. Keep lint and type
settings in the project's Ruff and Pyright configuration.

```bash
papilio check
papilio check --app billing --app users
papilio check --layer services --tool pyright
papilio check --app billing --layer api --tool ruff
```

Choose the scope that corresponds to the change. Ruff reports lint and
formatting findings by default, and `--fix` applies Ruff fixes and formatting
to the selected files. Pyright may follow imports to resolve types. Run
unit tests for service logic, integration tests for wiring and native
resources, and runtime tests for real process startup or shutdown.

`papilio reset platform` previews starter platform replacements.
`papilio reset platform --file web.py --apply` backs up the old file before
restoring the template. Inspect the reported `.papilio/backups/platform-*`
directory and its manifest for original and newly created files. Restore
originals using their paths in the backup; the manifest lists files that
were absent before the reset.

Read the [shared verification guide](../standards/common/verification.md)
for evidence, targeted testing and environment isolation.
