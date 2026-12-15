from pathlib import Path

import pytest
from typer.testing import CliRunner

from papilio.cli import main
from papilio.cli.layouts import Layout

ENTRIES = {
    "codex": "AGENTS.md",
    "generic": "AGENTS.md",
    "claude": "CLAUDE.md",
    "gemini": "GEMINI.md",
    "copilot": ".github/copilot-instructions.md",
    "cursor": "AGENTS.md",
    "windsurf": "AGENTS.md",
}
GUIDES = Path("docs/engineering/papilio/guides")
TOPICS = ("data.md", "execution.md", "review.md")
CORE = "# $HOME — راهنما\n" + "\n".join(f"`{GUIDES.as_posix()}/{name}`" for name in TOPICS)
CLI = CliRunner()


@pytest.fixture
def profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    checkout = tmp_path / "local standards"
    monkeypatch.setenv("PAPILIO_STANDARDS_DIR", str(checkout))
    root = checkout / "profiles/papilio"
    (root / "layouts").mkdir(parents=True)
    (root / "guides").mkdir()
    (root / "core.md").write_text(f" \n{CORE}\n\n", encoding="utf-8")
    for layout in Layout:
        (root / f"layouts/{layout}.md").write_bytes(f"  # {layout} ${{name}} \n".encode())
    for name in TOPICS:
        (root / "guides" / name).write_bytes(f"\r\n{name} £ $PATH\r\n\r\n".encode())
    return root


def snapshot(root: Path) -> dict[Path, bytes | None]:
    return {
        path.relative_to(root): path.read_bytes() if path.is_file() else None
        for path in root.rglob("*")
    }


def new(root: Path, *args: str) -> None:
    result = CLI.invoke(main, ["new", "orders", "--path", str(root), *args])
    assert result.exit_code == 0, result.output


def assert_files(root: Path, profile: Path, entries: set[str], layout: str = "modular") -> None:
    present = {name for name in ENTRIES.values() if (root / name).exists()}
    assert present == entries
    body = f"{CORE}\n\n# {layout} ${{name}}\n".encode()
    for entry in entries:
        assert (root / entry).read_bytes() == body
    for topic in TOPICS:
        guide = root / GUIDES / topic
        assert list(root.rglob(topic)) == [guide]
        assert guide.read_bytes() == (profile / "guides" / topic).read_bytes()


def test_no_selection_skips_stale_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    baseline = tmp_path / "baseline"
    new(baseline)
    assert not any((baseline / name).exists() for name in ENTRIES.values())
    assert not (baseline / "docs").exists()
    monkeypatch.setenv("PAPILIO_STANDARDS_DIR", "stale")
    monkeypatch.setenv("PAPILIO_AGENTS", "  , ")
    new(tmp_path / "blank")
    monkeypatch.setenv("PAPILIO_AGENTS", "invalid")
    new(tmp_path / "disabled", "--no-agents")
    assert snapshot(baseline) == snapshot(tmp_path / "blank") == snapshot(tmp_path / "disabled")


@pytest.mark.parametrize(("name", "entry"), ENTRIES.items())
def test_single_entry(tmp_path: Path, profile: Path, name: str, entry: str) -> None:
    target = tmp_path / "project"
    new(target, "--agent", name)
    assert_files(target, profile, {entry})


def test_environment_and_repeated_flags(
    tmp_path: Path, profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PAPILIO_AGENTS", " codex, cursor, generic,claude, claude, windsurf ")
    new(tmp_path / "default")
    assert_files(tmp_path / "default", profile, {"AGENTS.md", "CLAUDE.md"})
    new(tmp_path / "custom", "--agent", "gemini", "--agent", "copilot", "--agent", "gemini")
    assert_files(tmp_path / "custom", profile, {"GEMINI.md", ENTRIES["copilot"]})


@pytest.mark.parametrize("layout", list(Layout))
def test_layout_snapshot_and_apps_without_source(
    tmp_path: Path, profile: Path, layout: Layout
) -> None:
    root = tmp_path / "custom path" / "orders-service"
    new(root, "--agent", "codex", "--layout", layout)
    assert_files(root, profile, {"AGENTS.md"}, layout)
    profile.rename(tmp_path / "moved")
    result = CLI.invoke(main, ["add", "app", "billing", "--path", str(root)])
    assert result.exit_code == 0, result.output
    apps = root / "src/orders/apps"
    for name in ("health", "billing"):
        for relative in layout.feature_paths(name).values():
            assert (apps / relative).is_file()
        assert (apps / name).exists() == (layout is Layout.MODULAR)
    platform = root / "src/orders/platform/config.py"
    platform.write_text("# local edit\n", encoding="utf-8")
    result = CLI.invoke(main, ["reset", "platform", "--apply", "--path", str(root)])
    assert result.exit_code == 0, result.output
    assert "class Config" in platform.read_text(encoding="utf-8")
    assert_files(root, tmp_path / "moved", {"AGENTS.md"}, layout)


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--agent", "codex", "--no-agents"], "--no-agents"),
        (["--agent", "other"], "Supported agents"),
        (["--agent", "codex"], "PAPILIO_STANDARDS_DIR"),
    ],
)
def test_invalid_selection(tmp_path: Path, args: list[str], message: str) -> None:
    root = tmp_path / "missing"
    result = CLI.invoke(main, ["new", "orders", "--path", str(root), *args], terminal_width=180)
    assert result.exit_code == 1
    assert message in result.stderr
    assert not root.exists()


@pytest.mark.parametrize(
    ("name", "content", "problem"),
    [
        ("core.md", b"\xff", "UTF-8"),
        ("guides/execution.md", None, "execution.md"),
        ("guides/data.md", b" \n", "Blank"),
        ("layouts/modular.md", b"\xff", "UTF-8"),
        ("core.md", "آ".encode() * 2048, "4096"),
    ],
)
def test_invalid_inputs_before_creation(
    tmp_path: Path, profile: Path, name: str, content: bytes | None, problem: str
) -> None:
    source = profile / name
    if content is None:
        source.unlink()
    else:
        source.write_bytes(content)
    target = tmp_path / "missing" / "project"
    result = CLI.invoke(
        main, ["new", "orders", "--path", str(target), "--agent", "claude"], terminal_width=240
    )
    assert result.exit_code == 1
    assert problem in result.stderr
    assert not target.parent.exists()


def test_selected_files_only_and_unreadable_inputs(tmp_path: Path, profile: Path) -> None:
    (profile / "layouts/mvc.md").unlink()
    new(tmp_path / "valid", "--agent", "generic")
    (profile / "guides/review.md").chmod(0)
    root = tmp_path / "missing"
    result = CLI.invoke(main, ["new", "orders", "--path", str(root), "--agent", "cursor"])
    assert result.exit_code == 1
    assert "Unreadable" in result.stderr
    assert not root.exists()


def test_relative_checkout_is_rejected(
    tmp_path: Path, profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PAPILIO_STANDARDS_DIR", profile.parents[1].name)
    result = CLI.invoke(main, ["new", "orders", "--agent", "claude"])
    assert result.exit_code == 1
    assert "absolute" in result.stderr
    assert not (tmp_path / "orders").exists()


def test_exact_utf8_budget_includes_separators(tmp_path: Path, profile: Path) -> None:
    layout = profile / "layouts/modular.md"
    remaining = 4096 - len(CORE.encode()) - 3
    layout.write_bytes(b"a" * remaining)
    target = tmp_path / "orders"
    result = CLI.invoke(main, ["new", "orders", "--agent", "generic", "--path", str(target)])
    assert result.exit_code == 1
    assert "4096" in result.stderr
    assert not target.exists()
    layout.write_bytes(b"a" * (remaining - 1))
    new(target, "--agent", "generic")
    assert (target / "AGENTS.md").stat().st_size == 4095
