from collections.abc import Callable
from importlib import import_module
from pathlib import Path
from re import finditer
from subprocess import CalledProcessError
from tomllib import loads
from urllib.parse import unquote

from pytest import MonkeyPatch
from typer.testing import CliRunner

from papilio.cli import main
from papilio.cli.agent_tools import AgentTool
from papilio.cli.new import create_project


def test_add_agents_preserves_existing_rules_and_installs_requested_profiles(
    tmp_path: Path,
) -> None:
    root = create_project("shop", tmp_path / "shop")
    agents = root / "AGENTS.md"
    agents.write_text("# Project rules owned by the user\n")
    command = ["add", "agents", "codex", "claude", "--path", str(root)]
    cli = CliRunner()

    preview = cli.invoke(main, [*command, "--dry-run"], terminal_width=160)
    assert preview.exit_code == 0, preview.output
    assert not (root / "guides").exists()
    assert "Kept" in preview.output

    result = cli.invoke(main, command, terminal_width=160)
    assert result.exit_code == 0, result.output
    assert agents.read_text() == "# Project rules owned by the user\n"
    assert (root / "CLAUDE.md").read_text() == "@AGENTS.md\n"
    assert len(list((root / ".agents/skills").glob("*/SKILL.md"))) == 9
    assert len(list((root / ".claude/skills").glob("*/SKILL.md"))) == 9
    assert not (root / ".cursor").exists()

    guides = root / "guides/papilio"
    assert "SessionHandler" in (guides / "database.md").read_text()
    assert "p95" in (guides / "performance.md").read_text()
    assert "Papilio Vector" in (guides / "sources.md").read_text()
    assert "platform/integrations/vector.py" in (guides / "vector.md").read_text()
    placement = (guides / "placement.md").read_text()
    assert "apps/<feature>/infra/<adapter>.py" in placement
    assert "apps/infra/<feature>/<adapter>.py" in placement
    assert "apps/controllers/<feature>.py" in placement
    assert (root / "guides/standards/python-web/AGENTS.md").is_file()


def test_add_every_agent_uses_its_profile_and_skill_directory(tmp_path: Path) -> None:
    root = create_project("shop", tmp_path / "shop")
    result = CliRunner().invoke(main, ["add", "agents", "all", "--path", str(root)])
    assert result.exit_code == 0, result.output

    for directory in (".agents", ".claude", ".github", ".cursor", ".gemini", ".windsurf"):
        skills = root / directory / "skills"
        assert len(list(skills.glob("*/SKILL.md"))) == 9
        assert (skills / "papilio-vector/SKILL.md").is_file()
    assert (root / ".github/copilot-instructions.md").is_file()
    assert (root / ".cursor/rules/papilio.mdc").is_file()
    assert (root / "GEMINI.md").is_file()
    assert (root / ".windsurf/rules/papilio.md").is_file()
    assert not (root / ".agents/skills/papilio-graphify/SKILL.md").exists()


def test_add_agent_tools_installs_only_on_apply(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    root = create_project("shop", tmp_path / "shop")
    manifest = root / "pyproject.toml"
    original = manifest.read_text(encoding="utf-8")
    agents = root / "AGENTS.md"
    agents.write_text("# Project rules owned by the user\n", encoding="utf-8")
    cli = CliRunner()
    command = [
        "add",
        "tool",
        "graphify",
        "ast-grep",
        "--path",
        str(root),
        "--agent",
        "codex",
        "--agent",
        "claude",
    ]
    installs: list[list[AgentTool]] = []

    def install(
        path: Path, tools: list[AgentTool], candidate: str, advance: Callable[[str], None]
    ) -> str:
        assert path == root
        assert loads(candidate)["dependency-groups"]["graphify"] == ["graphifyy>=0.9.118,<0.10"]
        installs.append(tools)
        advance("Installing tool packages")
        return "Installer notice [literal]"

    monkeypatch.setattr(import_module("papilio.cli.main"), "install_agent_tools", install)

    preview = cli.invoke(main, [*command, "--dry-run"], terminal_width=160)
    assert preview.exit_code == 0, preview.output
    assert "papilio-graphify/SKILL.md" in preview.output
    assert manifest.read_text(encoding="utf-8") == original
    assert not (root / ".agents").exists()
    assert not installs

    def failed_install(_: Path, __: list[AgentTool], ___: str, ____: Callable[[str], None]) -> str:
        raise CalledProcessError(1, ["pip", "install"], stderr="Unable to resolve [package].")

    with monkeypatch.context() as patch:
        patch.setattr(import_module("papilio.cli.main"), "install_agent_tools", failed_install)
        failed = cli.invoke(main, command, terminal_width=160)
        assert failed.exit_code == 1
        assert "Unable to resolve [package]." in failed.stderr
        assert "Tool installation failed with exit code 1." in failed.stderr
        assert not failed.stdout
        assert manifest.read_text(encoding="utf-8") == original
        assert not (root / ".agents").exists()

    for _ in range(2):
        result = cli.invoke(main, command, terminal_width=160)
        assert result.exit_code == 0, result.output
        assert "Preparing tools:" in result.stderr
        assert "Installing tool packages" in result.stderr
        assert "Saving tool settings and skills" in result.stderr
        assert "Development tools are ready" in result.stderr
        assert "Installer notice [literal]" in result.stderr
        assert "Installed development tools" in result.stdout

    settings = loads(manifest.read_text(encoding="utf-8"))
    assert settings["project"]["dependencies"] == loads(original)["project"]["dependencies"]
    assert settings["dependency-groups"]["graphify"] == ["graphifyy>=0.9.118,<0.10"]
    assert len(settings["dependency-groups"]["ast-grep"]) == 1
    assert installs == [[AgentTool.GRAPHIFY, AgentTool.AST_GREP]] * 2
    for profile in (".agents", ".claude"):
        skill = root / profile / "skills/papilio-graphify/SKILL.md"
        assert "papilio tool graphify extract src --code-only" in skill.read_text(encoding="utf-8")
        assert (root / profile / "skills/papilio-ast-grep/SKILL.md").is_file()
    assert agents.read_text(encoding="utf-8") == "# Project rules owned by the user\n"
    assert not (root / ".cursor").exists()
    assert not (root / ".papilio").exists()
    assert not (root / "CLAUDE.md").exists()
    assert not (root / ".agents/skills/papilio-vector").exists()


def test_add_tool_can_install_without_an_agent(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    root = create_project("shop", tmp_path / "shop")
    seen: list[AgentTool] = []

    def install(_: Path, tools: list[AgentTool], __: str, advance: Callable[[str], None]) -> str:
        seen.extend(tools)
        advance("Installing tool packages")
        return ""

    monkeypatch.setattr(import_module("papilio.cli.main"), "install_agent_tools", install)
    result = CliRunner().invoke(main, ["add", "tool", "ast-grep", "--path", str(root)])
    assert result.exit_code == 0, result.output
    assert seen == [AgentTool.AST_GREP]
    assert not (root / ".agents").exists()
    assert not (root / "AGENTS.md").exists()


def test_tool_command_passes_native_flags_and_exit_status(monkeypatch: MonkeyPatch) -> None:
    seen: list[tuple[AgentTool, list[str]]] = []

    def native(_: Path, tool: AgentTool, args: list[str]) -> int:
        seen.append((tool, args))
        return 4

    monkeypatch.setattr(import_module("papilio.cli.main"), "run_agent_tool", native)
    cli = CliRunner()
    args = ["query", "where are providers?", "--graph", "graph.json", "--budget", "700"]
    assert cli.invoke(main, ["tool", "graphify", *args]).exit_code == 4
    assert cli.invoke(main, ["tool", "ast-grep", "--help"]).exit_code == 4
    assert seen == [(AgentTool.GRAPHIFY, args), (AgentTool.AST_GREP, ["--help"])]


def test_installed_skill_references_and_metadata(tmp_path: Path) -> None:
    root = create_project("shop", tmp_path / "shop")
    result = CliRunner().invoke(main, ["add", "agents", "all", "--path", str(root)])
    assert result.exit_code == 0, result.output

    skills = sorted(root.glob(".*/skills/*/SKILL.md"))
    assert len(skills) == 54
    files = [root / "AGENTS.md", *root.glob("guides/**/*.md"), *skills]
    for document in files:
        text = document.read_text(encoding="utf-8")
        for linked in finditer(r"\[[^\]\n]+\]\(([^ )\n]+)\)", text):
            url = linked[1]
            if "://" in url or url.startswith(("#", "mailto:")):
                continue
            path = unquote(url.split("#", 1)[0])
            assert (document.parent / path).exists(), (document.relative_to(root), path)
    for skill in skills:
        frontmatter = skill.read_text(encoding="utf-8").split("---", 2)[1]
        assert f"\nname: {skill.parent.name}\n" in frontmatter
        description = next(
            line for line in frontmatter.splitlines() if line.startswith("description: ")
        )
        assert 0 < len(description.removeprefix("description: ")) <= 1024
