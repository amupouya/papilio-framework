from pathlib import Path

import pytest

from papilio.cli.quality import CheckTool, check_commands


def test_commands_pass_the_same_scope_to_each_native_tool() -> None:
    root = Path("/project")
    python = root / ".venv/bin/python"
    paths = [Path("src/shop/apps/api/billing.py"), Path("src/shop/apps/api/users.py")]

    commands = check_commands(root, python, paths, CheckTool.ALL)

    assert [command[2] for command in commands] == ["ruff", "ruff", "pyright"]
    assert commands[0][-2:] == commands[1][-2:] == commands[2][-2:] == list(map(str, paths))
    assert "--check" in commands[1]
    assert "--pythonpath" in commands[2]


def test_fix_and_tool_selection() -> None:
    root = Path("/project")
    python = root / ".venv/bin/python"
    commands = check_commands(root, python, [], CheckTool.RUFF, fix=True)

    assert len(commands) == 2
    assert "--fix" in commands[0]
    assert "--check" not in commands[1]
    assert commands[0][-1] == commands[1][-1] == "."
    with pytest.raises(ValueError, match="applies to Ruff"):
        check_commands(root, python, [], CheckTool.PYRIGHT, fix=True)
