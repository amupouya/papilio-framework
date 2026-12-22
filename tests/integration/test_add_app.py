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
            "billing/api/billing.py",
            "billing/providers.py",
            "domain/billing.py",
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
    assert 'router.get("/billing", name="billing")' in (apps / route).read_text(encoding="utf-8")
    assert (apps / provider).is_file()
    path = apps / "billing" / contract if layout is Layout.MODULAR else apps / contract
    assert path.is_file()
    assert (project / "tests" / "integration" / "test_billing_app.py").is_file()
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
    existing.mkdir()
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


def test_add_features_to_one_app_is_previewable_and_preserves_existing_files(
    tmp_path: Path,
) -> None:
    root = create_project("orders", tmp_path / "demo")
    runner = CliRunner()
    suffix = ["--path", str(root)]
    assert runner.invoke(main, ["add", "app", "shop", *suffix]).exit_code == 0
    base = root / "src/orders/apps/shop"
    provider = base / "providers.py"
    with provider.open("a") as file:
        file.write("# Local registration notes\n")
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file() and p != provider}
    for feature in ("products", "orders"):
        command = ["add", "feature", feature, "--app", "shop", *suffix]
        previous = provider.read_bytes()
        preview = runner.invoke(main, [*command, "--dry-run"])
        assert provider.read_bytes() == previous
        assert preview.exit_code == 0, preview.output
        assert not (base / "domain" / f"{feature}.py").exists()
        result = runner.invoke(main, command)
        assert result.exit_code == 0, result.output
        for section in ("domain", "services", "api", "cli"):
            assert (base / section / f"{feature}.py").is_file()
        updated = provider.read_text()
        assert runner.invoke(main, command).exit_code == 1
        assert provider.read_text() == updated
    assert "# Local registration notes" in provider.read_text()
    assert all(p.read_bytes() == text for p, text in before.items())
    assert not (base / "contracts").exists()
    assert "ProductsReader" in (base / "domain/products.py").read_text()
    assert not (base / "domain/data.py").exists()


def test_feature_preserves_custom_provider_wiring(tmp_path: Path) -> None:
    root = create_project("orders", tmp_path / "demo")
    base = root / "src/orders/apps/health"
    provider = base / "providers.py"
    custom = "from dishka import Provider\n\ncustom = Provider()\n"
    provider.write_text(custom)
    command = ["add", "feature", "checks", "--app", "health", "--path", str(root)]

    result = CliRunner().invoke(main, command)

    assert result.exit_code == 0, result.output
    assert provider.read_text() == custom
    assert (base / "services/checks.py").is_file()
    assert "providers.py" in result.output


def test_feature_requires_an_existing_modular_app(tmp_path: Path) -> None:
    root = create_project("orders", tmp_path / "demo")
    command = ["add", "feature", "products", "--app", "missing", "--path", str(root)]
    result = CliRunner().invoke(main, command)
    assert result.exit_code == 1 and "Create the app first" in result.output
    assert not (root / "src/orders/apps/missing").exists()


def test_feature_rejects_symlinked_section_without_writing(tmp_path: Path) -> None:
    root = create_project("orders", tmp_path / "demo")
    runner = CliRunner()
    suffix = ["--path", str(root)]
    assert runner.invoke(main, ["add", "app", "shop", *suffix]).exit_code == 0
    outside = tmp_path / "outside"
    outside.mkdir()
    (root / "src/orders/apps/shop/tasks").symlink_to(outside, target_is_directory=True)
    (root / "src/orders/apps/shop/domain").rename(root / "src/orders/apps/shop/old_domain")
    (root / "src/orders/apps/shop/domain").symlink_to(outside, target_is_directory=True)
    result = runner.invoke(main, ["add", "feature", "products", "--app", "shop", *suffix])
    assert result.exit_code == 1
    assert not list(outside.iterdir())
    assert not (root / "src/orders/apps/shop/api/products.py").exists()
