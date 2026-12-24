from pathlib import Path
from tomllib import loads

import pytest
from typer.testing import CliRunner

from papilio.cli import main
from papilio.cli.new import create_project
from papilio.cli.project import doctor
from papilio.cli.task_recipes import BROKERS, Broker


@pytest.mark.parametrize(
    "broker",
    [b for b in BROKERS.values() if b.engine != "celery"],
    ids=[b.key for b in BROKERS.values() if b.engine != "celery"],
)
def test_result_recipes_generate_valid_repeatable_projects(tmp_path: Path, broker: Broker) -> None:
    root = create_project("orders", tmp_path / "demo")
    runner = CliRunner()
    command = [
        "add",
        "tasks",
        broker.engine,
        "--broker",
        broker.transport,
        "--results",
        "redis",
        "--path",
        str(root),
    ]
    result = runner.invoke(main, command)
    assert result.exit_code == 0, result.output
    assert not doctor(root)
    config = (root / "config.yml").read_text()
    assert "results:" in config and "backend: redis" in config
    assert config == (root / "config.example.yml").read_text()
    manifest = loads((root / "pyproject.toml").read_text())
    dependencies = " ".join(manifest["project"]["dependencies"])
    assert "papilio-redis" in dependencies
    extra = "taskiq-redis" if broker.engine == "taskiq" else "faststream-results-redis"
    assert extra in dependencies
    for module in root.rglob("*.py"):
        compile(module.read_text(), str(module), "exec")
    result = runner.invoke(main, command)
    assert result.exit_code == 0 and "up to date" in result.output


def test_add_results_to_existing_named_worker_preserves_settings(tmp_path: Path) -> None:
    root = create_project("orders", tmp_path / "demo")
    runner = CliRunner()
    command = [
        "add",
        "tasks",
        "faststream",
        "--broker",
        "nats",
        "--name",
        "reports",
        "--path",
        str(root),
    ]
    assert runner.invoke(main, command).exit_code == 0
    config = root / "config.yml"
    previous = config.read_text().replace("4222", "4555")
    config.write_text(previous)
    with_results = [*command, "--results", "redis"]
    assert runner.invoke(main, [*with_results, "--dry-run"]).exit_code == 0
    assert config.read_text() == previous
    result = runner.invoke(main, with_results)
    assert result.exit_code == 0, result.output
    assert "4555" in config.read_text()
    assert "orders:faststream_reports" in config.read_text()
    assert not doctor(root)
    assert runner.invoke(main, command).exit_code == 0
    assert "results:" in config.read_text()


@pytest.mark.parametrize("options", [["tasks", "celery"], ["app", "demo"], ["tasks", "all"]])
def test_results_on_unsupported_target_make_no_edits(tmp_path: Path, options: list[str]) -> None:
    root = create_project("orders", tmp_path / "demo")
    manifest = root / "pyproject.toml"
    before = manifest.read_bytes()
    result = CliRunner().invoke(main, ["add", *options, "--results", "redis", "--path", str(root)])
    assert result.exit_code != 0
    assert manifest.read_bytes() == before


def test_enable_results_preserves_custom_worker(tmp_path: Path) -> None:
    root = create_project("orders", tmp_path / "demo")
    runner = CliRunner()
    command = ["add", "tasks", "taskiq", "--broker", "nats", "--path", str(root)]
    assert runner.invoke(main, command).exit_code == 0
    worker = root / "src/orders/platform/taskiq.py"
    worker.write_text(worker.read_text() + "\n# Custom startup hook\n")
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}

    result = runner.invoke(main, [*command, "--results", "redis"])

    assert result.exit_code != 0
    assert "edited worker" in result.output
    assert before == {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
