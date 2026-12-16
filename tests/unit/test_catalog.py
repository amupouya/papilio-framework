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


@pytest.mark.parametrize(
    ("group", "backend"),
    [("cache", "redis"), ("cache", "layered"), ("cache", "memory"), ("ratelimit", "redis")],
)
def test_backend_listing_matches_generated_wiring(group: str, backend: str) -> None:
    options = {entry.name: entry for entry in capabilities(group)}
    assert options[backend].mode == "recipe"
    choices = select(group, [backend])
    assert all(entry.mode == "recipe" for entry in choices)
    assert any(entry.integration == group for entry in choices)
    assert any(entry.integration == "redis" for entry in choices) == (backend != "memory")
