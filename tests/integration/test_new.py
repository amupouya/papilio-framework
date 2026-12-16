from importlib.metadata import version
from pathlib import Path
from tomllib import loads

import pytest
from typer.testing import CliRunner

from papilio.cli import main


def test_version_prints_the_installed_version_without_a_command() -> None:
    result = CliRunner().invoke(main, ["--version"])

    assert result.exit_code == 0
    assert result.stdout == f"{version('papilio-framework')}\n"
    assert not result.stderr


def test_new_writes_the_modular_project(tmp_path: Path) -> None:
    target = tmp_path / "orders-api"
    created = CliRunner().invoke(main, ["new", "orders-api", "--path", str(target)])

    assert created.exit_code == 0, created.output
    assert (target / "config.yml").read_bytes() == (target / "config.example.yml").read_bytes()
    assert (target / ".gitignore").is_file()
    assert "orders_api.apps" in (target / "config.yml").read_text()
    project = loads((target / "pyproject.toml").read_text())
    assert project["project"]["scripts"] == {"orders-api": "orders_api.app:main"}

    package = target / "src" / "orders_api"
    assert (package / "cli" / "Procfile").is_file()
    assert (package / "platform" / "web.py").is_file()
    feature = package / "apps" / "health"
    assert (feature / "api" / "public.py").is_file()
    assert (feature / "contracts" / "services.py").is_file()
    assert (feature / "domain" / "data.py").is_file()
    assert (feature / "services" / "read.py").is_file()
    for group in ("unit", "integration", "runtime"):
        assert list((target / "tests" / group).glob("test_*.py"))
    for path in target.rglob("*.py"):
        compile(path.read_text(encoding="utf-8"), str(path), "exec")


def test_new_will_not_overwrite_existing_files(tmp_path: Path) -> None:
    existing = tmp_path / "config.yml"
    existing.write_text("custom configuration")
    refused = CliRunner().invoke(main, ["new", "orders", "--path", str(tmp_path)])

    assert refused.exit_code != 0
    assert existing.read_text() == "custom configuration"


@pytest.mark.parametrize(
    ("layout", "route", "provider", "section"),
    [
        ("modular", "health/api/public.py", "health/providers.py", "api"),
        ("layered", "api/health.py", "providers/health.py", "api"),
        ("mvc", "controllers/health.py", "providers/health.py", "controllers"),
    ],
)
def test_new_places_feature_files_in_selected_architecture(
    tmp_path: Path, layout: str, route: str, provider: str, section: str
) -> None:
    target = tmp_path / "demo"
    result = CliRunner().invoke(main, ["new", "demo", "--layout", layout, "--path", str(target)])

    assert result.exit_code == 0, result.output
    apps = target / "src" / "demo" / "apps"
    assert (apps / route).is_file()
    assert (apps / provider).is_file()
    assert (apps / "views" / "health.py").exists() == (layout == "mvc")
    assert f"api: {section}" in (target / "config.yml").read_text()
    readme = (target / "README.md").read_text()
    assert f"`{layout}`" in readme
    assert f"(src/demo/apps/{route})" in readme
    assert f"(src/demo/apps/{provider})" in readme
    assert "papilio add app billing --dry-run" in readme


def test_new_rolls_back_its_own_files_after_a_late_collision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "nested" / "orders"
    original = Path.mkdir

    def add_competing_file(
        self: Path, mode: int = 0o777, parents: bool = False, exist_ok: bool = False
    ) -> None:
        original(self, mode, parents, exist_ok)
        if self == target:
            (target / "config.yml").write_bytes(b"written by another process")

    monkeypatch.setattr(Path, "mkdir", add_competing_file)
    result = CliRunner().invoke(main, ["new", "orders", "--path", str(target)])

    assert result.exit_code == 1
    assert list(target.iterdir()) == [target / "config.yml"]
    assert (target / "config.yml").read_bytes() == b"written by another process"
