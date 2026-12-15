from collections.abc import Callable
from importlib import import_module
from pathlib import Path
from subprocess import CalledProcessError
from tomllib import loads

from pytest import MonkeyPatch
from rich.text import Text
from typer.testing import CliRunner

from papilio.cli import main
from papilio.cli.new import create_project
from papilio.cli.tools import DevelopmentTool


def test_agent_installation_is_unavailable(tmp_path: Path) -> None:
    root = create_project("shop", tmp_path / "shop")
    cli = CliRunner()

    agents = cli.invoke(main, ["add", "agents", "codex", "--path", str(root)])
    assert agents.exit_code == 1, agents.output
    assert "Unknown capability group 'agents'" in agents.stderr

    skill = cli.invoke(main, ["add", "tool", "ast-grep", "--path", str(root), "--agent", "codex"])
    assert skill.exit_code == 2, skill.output
    diagnostic = Text.from_ansi(skill.stderr)
    assert "No such option: --agent" in diagnostic.plain
    assert not (root / "AGENTS.md").exists()
    assert not (root / ".agents").exists()
    assert not (root / "guides").exists()
    assert not (root / ".papilio").exists()


def test_add_tools_installs_only_on_apply(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    # Redirected progress reports every step. A live display can coalesce updates.
    monkeypatch.setenv("TERM", "dumb")
    root = create_project("shop", tmp_path / "shop")
    manifest = root / "pyproject.toml"
    original = manifest.read_text(encoding="utf-8")
    agents = root / "AGENTS.md"
    agents.write_text("# Project rules owned by the user\n", encoding="utf-8")
    cli = CliRunner()
    command = ["add", "tool", "graphify", "ast-grep", "--path", str(root)]
    installs: list[list[DevelopmentTool]] = []

    def install(
        path: Path, tools: list[DevelopmentTool], candidate: str, advance: Callable[[str], None]
    ) -> str:
        assert path == root
        assert loads(candidate)["dependency-groups"]["graphify"] == ["graphifyy>=0.9.118,<0.10"]
        installs.append(tools)
        advance("Installing tool packages")
        return "Installer notice [literal]"

    monkeypatch.setattr(import_module("papilio.cli.main"), "install_tools", install)

    preview = cli.invoke(main, [*command, "--dry-run"], terminal_width=160)
    assert preview.exit_code == 0, preview.output
    assert "Will install graphify in .papilio/tools/" in preview.output
    assert manifest.read_text(encoding="utf-8") == original
    assert not installs

    def failed_install(
        _: Path, __: list[DevelopmentTool], ___: str, ____: Callable[[str], None]
    ) -> str:
        raise CalledProcessError(1, ["pip", "install"], stderr="Unable to resolve [package].")

    with monkeypatch.context() as patch:
        patch.setattr(import_module("papilio.cli.main"), "install_tools", failed_install)
        failed = cli.invoke(main, command, terminal_width=160)
        assert failed.exit_code == 1
        assert "Unable to resolve [package]." in failed.stderr
        assert "Tool installation failed with exit code 1." in failed.stderr
        assert not failed.stdout
        assert manifest.read_text(encoding="utf-8") == original

    for _ in range(2):
        result = cli.invoke(main, command, terminal_width=160)
        assert result.exit_code == 0, result.output
        assert "Preparing tools:" in result.stderr
        assert "Installing tool packages" in result.stderr
        assert "Saving tool settings" in result.stderr
        assert "Development tools are ready" in result.stderr
        assert "Installer notice [literal]" in result.stderr

    settings = loads(manifest.read_text(encoding="utf-8"))
    assert settings["project"]["dependencies"] == loads(original)["project"]["dependencies"]
    assert settings["dependency-groups"]["graphify"] == ["graphifyy>=0.9.118,<0.10"]
    assert len(settings["dependency-groups"]["ast-grep"]) == 1
    assert installs == [[DevelopmentTool.GRAPHIFY, DevelopmentTool.AST_GREP]] * 2
    assert agents.read_text(encoding="utf-8") == "# Project rules owned by the user\n"
    assert not (root / ".agents").exists()


def test_tool_command_passes_native_flags_and_exit_status(monkeypatch: MonkeyPatch) -> None:
    seen: list[tuple[DevelopmentTool, list[str]]] = []

    def native(_: Path, tool: DevelopmentTool, args: list[str]) -> int:
        seen.append((tool, args))
        return 4

    monkeypatch.setattr(import_module("papilio.cli.main"), "run_tool", native)
    cli = CliRunner()
    args = ["query", "where are providers?", "--graph", "graph.json", "--budget", "700"]
    assert cli.invoke(main, ["tool", "graphify", *args]).exit_code == 4
    assert cli.invoke(main, ["tool", "ast-grep", "--help"]).exit_code == 4
    assert seen == [(DevelopmentTool.GRAPHIFY, args), (DevelopmentTool.AST_GREP, ["--help"])]
