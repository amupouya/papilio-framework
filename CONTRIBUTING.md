# Contributing to Papilio

Use Python 3.11–3.14 and install the development dependencies with
`python -m pip install --group dev -e .`. Run Ruff and Pyright before
committing changes.

Run `python -m pytest tests/unit` and `python -m pytest tests/integration`.
Build a wheel with `python -m build` and verify the installed CLI outside the
checkout. Generate a project there and run the project's own tests with Python
3.13 or 3.14.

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
