from pathlib import Path
from tomllib import loads

import pytest
from packaging.requirements import Requirement
from typer.testing import CliRunner

from papilio.cli import main
from papilio.cli.new import create_project


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return create_project("orders-demo", tmp_path / "orders")


def test_add_tools_merges_extras_without_duplication(project: Path) -> None:
    runner = CliRunner()
    command = ["add", "tools", "numeric", "--path", str(project)]
    for _ in range(2):
        result = runner.invoke(main, command)
        assert result.exit_code == 0, result.output

    manifest = loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    requirements = [Requirement(value) for value in manifest["project"]["dependencies"]]
    tools = [requirement for requirement in requirements if requirement.name == "papilio-tools"]
    assert len(tools) == 1
    assert tools[0].extras == {"settings-dishka", "settings-yaml", "numeric"}


def test_rich_list_shows_bundled_tools_and_installable_extras() -> None:
    result = CliRunner().invoke(main, ["list", "tools"], terminal_width=140)
    assert result.exit_code == 0, result.output
    assert "discovery" in result.output and "bundled" in result.output
    assert "numeric" in result.output and "dependency" in result.output


def test_add_redis_previews_and_preserves_existing_config(project: Path) -> None:
    runner = CliRunner()
    active = project / "config.yml"
    active.write_text("# local custom values\nname: local\n", encoding="utf-8")
    initial = active.read_bytes()
    adapter = project / "src" / "orders_demo" / "platform" / "integrations" / "redis.py"
    command = ["add", "redis", "--path", str(project)]

    preview = runner.invoke(main, [*command, "--dry-run"], terminal_width=140)
    assert preview.exit_code == 0, preview.output
    assert "config.yml" in preview.output
    assert active.read_bytes() == initial
    assert not adapter.exists()

    result = runner.invoke(main, command)
    assert result.exit_code == 0, result.output
    assert adapter.exists()
    assert "# local custom values" in active.read_text(encoding="utf-8")
    assert "redis://127.0.0.1:6379/0" in (project / "config.example.yml").read_text()
    for path in (active, project / "config.example.yml", project / "pyproject.toml"):
        original = path.read_bytes()
        rerun = runner.invoke(main, command)
        assert rerun.exit_code == 0, rerun.output
        assert path.read_bytes() == original

    active.write_text("redis: {url: ''}\n", encoding="utf-8")
    doctor = runner.invoke(main, ["doctor", "--path", str(project)])
    assert doctor.exit_code == 1
    assert "redis.url" in doctor.output


def test_invalid_config_blocks_recipe_before_writing_manifest(project: Path) -> None:
    (project / "config.yml").write_text("- invalid structure\n", encoding="utf-8")
    manifest = project / "pyproject.toml"
    initial = manifest.read_bytes()
    result = CliRunner().invoke(main, ["add", "redis", "--path", str(project)])

    assert result.exit_code == 1
    assert manifest.read_bytes() == initial


def test_add_cache_wires_config_providers_and_execution_once(project: Path) -> None:
    runner = CliRunner()
    command = ["add", "cache", "--path", str(project)]
    source = project / "src" / "orders_demo"
    adapter = source / "platform" / "integrations" / "cache.py"
    manifest = project / "pyproject.toml"
    result = runner.invoke(main, [*command, "--dry-run"], terminal_width=140)
    assert result.exit_code == 0, result.output
    assert "cache.py" in result.output
    assert not adapter.exists()

    result = runner.invoke(main, command)
    assert result.exit_code == 0, result.output
    requirements = [
        Requirement(value)
        for value in loads(manifest.read_text(encoding="utf-8"))["project"]["dependencies"]
    ]
    (cache,) = [requirement for requirement in requirements if requirement.name == "papilio-cache"]
    assert cache.extras == {"dishka", "layered"}
    assert "0.1.0" not in cache.specifier
    assert "0.1.1" in cache.specifier
    config = source / "platform" / "config.py"
    web = source / "platform" / "web.py"
    cli = source / "cli" / "scope.py"
    assert "cache: CacheConfig | None" in config.read_text(encoding="utf-8")
    assert "add_middleware(CacheMiddleware)" in web.read_text(encoding="utf-8")
    assert "cache.bind(await resolve_cache" in cli.read_text(encoding="utf-8")
    files = (adapter, manifest, config, web, cli, project / "config.yml")
    before = [path.read_bytes() for path in files]
    rerun = runner.invoke(main, command)
    assert rerun.exit_code == 0, rerun.output
    assert [path.read_bytes() for path in files] == before


def test_add_all_tools_registers_every_optional_extra(project: Path) -> None:
    result = CliRunner().invoke(main, ["add", "tools", "all", "--path", str(project)])
    assert result.exit_code == 0, result.output
    manifest = loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    installed = [Requirement(value) for value in manifest["project"]["dependencies"]]
    (requirement,) = [value for value in installed if value.name == "papilio-tools"]
    assert requirement.extras == {"numeric", "process", "settings-dishka", "settings-yaml", "wings"}
