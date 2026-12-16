import pytest
from packaging.requirements import Requirement

from papilio.cli.catalog import capabilities, select


def test_tools_distinguish_base_and_extras() -> None:
    tools = {entry.name: entry for entry in select("tools", ["all"])}

    assert tools["discovery"].mode == "bundled"
    assert tools["validators"].mode == "bundled"
    assert Requirement(tools["numeric"].requirement).extras == {"numeric"}
    assert Requirement(tools["settings"].requirement).extras == {"settings-dishka", "settings-yaml"}


def test_select_resolves_native_broker_choices() -> None:
    (entry,) = select("tasks", ["taskiq"], "redis")
    assert Requirement(entry.requirement).extras == {"taskiq-redis", "taskiq-dishka"}
    assert entry.mode == "recipe"
    assert entry.integration == "taskiq-redis-list"


def test_groups_are_individually_selectable() -> None:
    for group in {entry.group for entry in capabilities()}:
        assert all(entry.group == group for entry in capabilities(group))


def test_select_rejects_nonexistent_options() -> None:
    with pytest.raises(ValueError, match="Unknown tasks option"):
        select("tasks", ["taskiq"], "unknown")
