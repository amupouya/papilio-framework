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


@pytest.mark.parametrize(
    ("group", "examples"),
    [
        (
            "tools",
            (
                "thread.run",
                "papilio_tools.asyncio",
                "process.isolated",
                "wings.query",
                "numeric.array",
            ),
        ),
        ("redis", ("Client", "JsonCodec")),
        ("cache", ("RedisCache", "CacheProvider")),
        ("graph", ("in-memory", "Neo4j")),
        ("vector", ("Chroma", "Qdrant")),
    ],
)
def test_list_explains_when_to_select_each_integration(
    group: str, examples: tuple[str, ...]
) -> None:
    result = CliRunner().invoke(main, ["list", group], terminal_width=200)
    assert result.exit_code == 0, result.output
    assert f"papilio-{group} extra" not in result.output
    for example in examples:
        assert example in result.output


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
    assert cache.extras == {"dishka", "memory"}
    assert all(requirement.name != "papilio-redis" for requirement in requirements)
    assert not adapter.with_name("redis.py").exists()
    assert "redis:" not in (project / "config.yml").read_text()
    assert "0.1.0" not in cache.specifier
    assert "0.1.1" in cache.specifier
    config = source / "platform" / "config.py"
    web = source / "platform" / "web.py"
    cli = source / "cli" / "scope.py"
    assert "cache: CacheConfig | None" in config.read_text(encoding="utf-8")
    assert "CacheMiddleware" in web.read_text(encoding="utf-8")
    assert "cache.bind(" in cli.read_text(encoding="utf-8")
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


def test_cache_preserves_custom_python_and_survives_reset(project: Path) -> None:
    runner = CliRunner()
    package = project / "src/orders_demo"
    config = package / "platform/config.py"
    custom = config.read_text().replace("import BaseModel,", "import BaseModel, PositiveInt,")
    config.write_text(custom)
    for args in (["add", "cache"], ["doctor"]):
        result = runner.invoke(main, [*args, "--path", str(project)])
        assert result.exit_code == 0, result.output
    assert config.read_text() == custom
    result = runner.invoke(main, ["reset", "platform", "--apply", "--path", str(project)])
    assert result.exit_code == 0, result.output
    assert "cache: CacheConfig | None" in config.read_text()
    assert "CacheMiddleware" in (package / "platform/web.py").read_text()
    assert (package / "platform/integrations/cache.py").is_file()


@pytest.mark.parametrize("order", [("redis", "cache"), ("cache", "redis")])
def test_shared_cache_requires_an_explicit_redis_integration(
    project: Path, order: tuple[str, str]
) -> None:
    runner = CliRunner()
    for group in order:
        result = runner.invoke(main, ["add", group, "--path", str(project)])
        assert result.exit_code == 0, result.output
    assert (project / "src/orders_demo/platform/integrations/cache_redis.py").is_file()
    config = project / "config.yml"
    config.write_text("redis: {max_connections: 2}\ncache: {backend: layered}\n")
    assert runner.invoke(main, ["doctor", "--path", str(project)]).exit_code == 0
    config.write_text("redis: {max_connections: 1}\ncache: {backend: layered}\n")
    result = runner.invoke(main, ["doctor", "--path", str(project)])
    assert result.exit_code == 1
    assert "max_connections" in result.output


@pytest.mark.parametrize("value", ["false", "{backend: unknown}", "{ttl: 0}", "{backend: redis}"])
def test_doctor_rejects_bad_cache_configuration(project: Path, value: str) -> None:
    runner = CliRunner()
    assert runner.invoke(main, ["add", "cache", "--path", str(project)]).exit_code == 0
    (project / "config.yml").write_text(f"cache: {value}\n")
    result = runner.invoke(main, ["doctor", "--path", str(project)])
    assert result.exit_code == 1
    assert "cache" in result.output


def test_add_rolls_back_after_a_late_write_failure(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def snapshot() -> dict[Path, bytes]:
        return {file: file.read_bytes() for file in project.rglob("*") if file.is_file()}

    before = snapshot()
    replace = Path.replace

    def fail_active(self: Path, target: str | Path) -> Path:
        if target == project / "config.yml":
            raise OSError("injected write failure")
        return replace(self, target)

    monkeypatch.setattr(Path, "replace", fail_active)
    result = CliRunner().invoke(main, ["add", "redis", "--path", str(project)])
    assert result.exit_code == 1
    assert "injected write failure" in result.output
    assert snapshot() == before


@pytest.mark.parametrize("file", ["platform/config.py", "platform/web.py", "cli/scope.py"])
def test_missing_cache_hooks_are_reported_before_writes(project: Path, file: str) -> None:
    source = project / "src/orders_demo"
    path = source / file
    path.write_text("# Old starter\n")
    manifest = project / "pyproject.toml"
    before = manifest.read_bytes()
    result = CliRunner().invoke(main, ["add", "cache", "--path", str(project)])
    assert result.exit_code == 1
    assert file in result.output
    assert manifest.read_bytes() == before
    assert not (source / "platform/integrations/cache.py").exists()


def test_doctor_checks_shared_adapter_and_preserves_legacy_provider(project: Path) -> None:
    runner = CliRunner()
    for group in ("cache", "redis"):
        assert runner.invoke(main, ["add", group, "--path", str(project)]).exit_code == 0
    integrations = project / "src/orders_demo/platform/integrations"
    shared = integrations / "cache_redis.py"
    shared.unlink()
    (project / "config.yml").write_text("redis: {}\ncache: {backend: redis}\n")
    command = ["doctor", "--path", str(project)]
    assert runner.invoke(main, command).exit_code == 1
    legacy = integrations / "cache.py"
    original = "from papilio_cache.redis import RedisCache\n" + legacy.read_text()
    legacy.write_text(original)
    assert runner.invoke(main, command).exit_code == 0
    assert runner.invoke(main, ["add", "cache", "--path", str(project)]).exit_code == 0
    assert not shared.exists()
    assert legacy.read_text() == original


def test_add_rejects_linked_config_and_preserves_file_modes(project: Path) -> None:
    active = project / "config.yml"
    linked = project.parent / "settings.yml"
    active.rename(linked)
    active.symlink_to(linked)
    manifest = project / "pyproject.toml"
    before = manifest.read_bytes()
    command = ["add", "cache", "--path", str(project)]
    assert CliRunner().invoke(main, command).exit_code == 1
    assert manifest.read_bytes() == before
    active.unlink()
    linked.rename(active)
    active.chmod(0o600)
    assert CliRunner().invoke(main, command).exit_code == 0
    assert active.stat().st_mode & 0o777 == 0o600
