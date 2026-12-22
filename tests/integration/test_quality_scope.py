from pathlib import Path

import pytest
from typer.testing import CliRunner

from papilio.cli import main
from papilio.cli.apps import plan_app
from papilio.cli.features import write_new_files
from papilio.cli.layouts import Layout
from papilio.cli.new import create_project
from papilio.cli.quality import check_paths


@pytest.mark.parametrize(
    ("layout", "layer", "paths"),
    [
        (Layout.MODULAR, "api", ("billing/api", "inventory/api")),
        (Layout.LAYERED, "api", ("api/billing.py", "api/inventory.py")),
        (Layout.MVC, "controllers", ("controllers/billing.py", "controllers/inventory.py")),
    ],
)
def test_scopes_apply_the_apps_and_layer_intersection(
    tmp_path: Path, layout: Layout, layer: str, paths: tuple[str, str]
) -> None:
    root = create_project("shop", tmp_path / "shop", layout)
    write_new_files(plan_app(root, "billing"))
    write_new_files(plan_app(root, "inventory"))
    scope = check_paths(root, ["billing", "inventory", "billing"], [layer])
    base = Path("src/shop/apps")

    assert scope == [base / path for path in paths]
    assert check_paths(root, [], []) == []
    if layout is not Layout.MODULAR:
        assert check_paths(root, [], [layer]) == [base / layer]


def test_unknown_scope_errors_instead_of_checking_the_whole_project(tmp_path: Path) -> None:
    root = create_project("shop", tmp_path / "shop", Layout.LAYERED)
    result = CliRunner().invoke(main, ["check", "--path", str(root), "--app", "missing"])

    assert result.exit_code == 1
    assert "missing" in result.output
