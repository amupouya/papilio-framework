from pathlib import Path

import pytest
from typer.testing import CliRunner

from papilio.cli import main
from papilio.cli.layouts import Layout
from papilio.cli.new import create_project


@pytest.mark.parametrize(
    ("layout", "route", "provider", "contract"),
    [
        (
            Layout.MODULAR,
            "billing/api/__init__.py",
            "billing/providers.py",
            "contracts/__init__.py",
        ),
        (Layout.LAYERED, "api/billing.py", "providers/billing.py", "contracts/billing.py"),
        (Layout.MVC, "controllers/billing.py", "providers/billing.py", "contracts/billing.py"),
    ],
)
def test_add_app_creates_files_in_the_projects_layout(
    tmp_path: Path, layout: Layout, route: str, provider: str, contract: str
) -> None:
    project = create_project("orders-demo", tmp_path / "orders", layout)
    apps = project / "src" / "orders_demo" / "apps"
    original_config = (project / "config.yml").read_bytes()
    original_manifest = (project / "pyproject.toml").read_bytes()
    command = ["add", "app", "billing", "--path", str(project)]
    runner = CliRunner()

    preview = runner.invoke(main, [*command, "--dry-run"], terminal_width=160)
    assert preview.exit_code == 0, preview.output
    assert route in preview.output
    assert not (apps / route).exists()

    result = runner.invoke(main, command, terminal_width=160)
    assert result.exit_code == 0, result.output
    assert (apps / route).read_text() == ""
    assert (apps / provider).is_file()
    path = apps / "billing" / contract if layout is Layout.MODULAR else apps / contract
    assert path.is_file()
    assert not (project / "tests" / "integration" / "test_billing_app.py").exists()
    assert all(not file.read_text() for file in apps.rglob("*.py") if file.name != "__init__.py")
    assert (project / "config.yml").read_bytes() == original_config
    assert (project / "pyproject.toml").read_bytes() == original_manifest

    (apps / route).write_text("# personalized route\n", encoding="utf-8")
    rejected = runner.invoke(main, command, terminal_width=160)
    assert rejected.exit_code == 1
    assert "already exists" in rejected.output
    assert (apps / route).read_text(encoding="utf-8") == "# personalized route\n"


def test_layered_app_rejects_a_module_name_occupied_by_a_package(tmp_path: Path) -> None:
    project = create_project("orders-demo", tmp_path / "orders", Layout.LAYERED)
    apps = project / "src" / "orders_demo" / "apps"
    existing = apps / "api" / "billing"
    existing.mkdir(parents=True)
    (existing / "__init__.py").write_text("# existing API\n", encoding="utf-8")

    result = CliRunner().invoke(
        main, ["add", "app", "billing", "--path", str(project)], terminal_width=160
    )

    assert result.exit_code == 1
    assert "apps/api/billing" in result.output
    assert not (apps / "providers" / "billing.py").exists()


def test_add_app_rejects_the_name_of_an_existing_cli_command(tmp_path: Path) -> None:
    project = create_project("orders-demo", tmp_path / "orders")
    command = ["add", "app", "run", "--path", str(project)]

    result = CliRunner().invoke(main, command)

    assert result.exit_code == 1
    assert "not available" in result.output


def test_removed_feature_command_leaves_the_app_untouched(tmp_path: Path) -> None:
    project = create_project("orders", tmp_path / "orders")
    runner = CliRunner()
    suffix = ["--path", str(project)]
    assert runner.invoke(main, ["add", "app", "shop", *suffix]).exit_code == 0
    base = project / "src/orders/apps/shop"
    provider = base / "providers.py"
    provider.write_text("# custom")
    result = runner.invoke(main, ["add", "feature", "items", "--app", "shop", *suffix])
    assert result.exit_code != 0
    assert provider.read_text() == "# custom"
    assert not (base / "domain/items.py").exists()


def test_add_app_rejects_symlinked_layer(tmp_path: Path) -> None:
    project = create_project("orders", tmp_path / "orders", Layout.LAYERED)
    apps = project / "src/orders/apps"
    (apps / "api").symlink_to(tmp_path, target_is_directory=True)
    result = CliRunner().invoke(main, ["add", "app", "shop", "--path", str(project)])
    assert result.exit_code != 0
    assert not (tmp_path / "shop.py").exists()
