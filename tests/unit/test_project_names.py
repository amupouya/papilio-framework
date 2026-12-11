import pytest

from papilio.cli.new import project_names


@pytest.mark.parametrize("name", ["orders-api", "orders_api"])
def test_project_names_accept_distribution_and_package_spellings(name: str) -> None:
    assert project_names(name) == ("orders-api", "orders_api")


@pytest.mark.parametrize("name", ["class", "platform", "papilio", "../outside", "orders--api"])
def test_project_names_reject_invalid_or_conflicting_names(name: str) -> None:
    with pytest.raises(ValueError):
        project_names(name)
