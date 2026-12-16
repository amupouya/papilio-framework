# Contributing to Papilio

Use Python 3.11–3.14 and install the development dependencies with
`python -m pip install --group dev -e .`. Run Ruff and Pyright before
committing changes.

Run `python -m pytest tests/unit` and `python -m pytest tests/integration`.
Build a wheel with `python -m build` and verify the installed CLI outside the
checkout. Generate a project there and run the project's own tests with Python
3.13 or 3.14.

## Refresh the application guides

Maintain shared rules in the standards repository. Update the reviewed
snapshot in `papilio/_agent_profile/` explicitly when those rules change.
Use only the public application material and retain its license.

- Take the core, layouts and task guides from `profiles/papilio/`.
  Point the core to the local handbook index.
- Review `common/`, `python-common/` and `python-web/guides/` for application
  guidance. Copy the last directory to `python-web/` and resolve links
  within the handbook. Keep the project's decision rule and layout.
- Keep the index, Claude path rules and file list in `papilio/cli/agents.py`
  aligned. Keep private workspace instructions and personal skills out of
  both distributions.

Run `python -m pytest tests/integration/test_agents.py`. With the installed
wheel and `PAPILIO_STANDARDS_DIR` unset, generate each layout with
`--agent codex --agent claude` and repeat `papilio add agents codex claude
--dry-run` inside it. All selected files should be identical.

## Release

The GitHub repository is `amupouya/papilio-framework`. The distribution is
`papilio-framework` and the command is `papilio`. Configure a PyPI Trusted Publisher for owner
`amupouya`, repository `papilio-framework`, workflow `ci.yml`, and GitHub
environment `pypi`. For the first release, register it as a pending publisher
under the `papilio-framework` project name.

Match the Git tag to the version in `pyproject.toml` and add a version
section to the changelog. In GitHub Actions, dispatch **CI** on the verified
tag with **publish** enabled. CI verifies the distributions and generated
projects, publishes to PyPI, checks installation from PyPI, and then
creates the GitHub Release. Setting `TELEGRAM_CHANNEL` and
`TELEGRAM_BOT_TOKEN` enables delivery to the configured Telegram channel.
