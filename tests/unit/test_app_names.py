import pytest

from papilio.cli.features import app_names


@pytest.mark.parametrize("name", ["billing-reports", "billing_reports"])
def test_app_names_normalize_the_route_and_package_name(name: str) -> None:
    assert app_names(name) == ("billing-reports", "billing_reports")


@pytest.mark.parametrize("name", ["../billing", "billing--reports", "class", "run"])
def test_app_names_reject_invalid_names_or_reserved_cli_commands(name: str) -> None:
    with pytest.raises(ValueError):
        app_names(name)
