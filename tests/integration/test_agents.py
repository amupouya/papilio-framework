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


@pytest.mark.parametrize("layout", list(Layout))
def test_all_clients_share_one_set_of_project_guides(
    tmp_path: Path, profile: Path, layout: Layout
) -> None:
    target = tmp_path / "orders"
    options = [arg for agent in ENTRIES for arg in ("--agent", agent)]
    new(target, "--layout", layout, *options)
    assert_files(target, profile, set(ENTRIES.values()), layout)
    for entry in set(ENTRIES.values()):
        body = (target / entry).read_text(encoding="utf-8")
        for topic in TOPICS:
            relative = GUIDES / topic
            assert f"`{relative.as_posix()}`" in body
            assert (target / relative).is_file()
    assert not (target / ".papilio").exists()
    assert not (target / ".agents").exists()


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


def test_existing_project_preview_apply_repeat_and_extend(
    tmp_path: Path, profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "custom"
    new(root, "--layout", "mvc")
    before = snapshot(root)
    monkeypatch.chdir(root)
    monkeypatch.setenv("PAPILIO_AGENTS", "gemini")
    missing = CLI.invoke(main, ["add", "agents"])
    assert missing.exit_code == 1
    assert "Usage" in missing.stderr

    command = ["add", "agents", "claude", "claude"]
    preview = CLI.invoke(main, [*command, "--dry-run"])
    assert preview.exit_code == 0
    assert preview.stdout.count("Create  ") == 4
    for name in TOPICS:
        assert (GUIDES / name).as_posix() in preview.stdout
    assert snapshot(root) == before

    applied = CLI.invoke(main, command)
    assert applied.exit_code == 0, applied.output
    assert_files(root, profile, {"CLAUDE.md"}, "mvc")
    installed = snapshot(root)
    entry = root / "CLAUDE.md"
    stamp = entry.stat().st_mtime_ns
    repeated = CLI.invoke(main, command)
    assert repeated.exit_code == 0
    assert repeated.stdout.count("Skip (identical)") == 4
    assert snapshot(root) == installed
    extended = CLI.invoke(main, [*command, "codex", "cursor", "windsurf"])
    assert extended.exit_code == 0
    assert extended.stdout.count("Created  AGENTS.md") == 1
    assert entry.stat().st_mtime_ns == stamp
    assert_files(root, profile, {"CLAUDE.md", "AGENTS.md"}, "mvc")


def test_conflicts_list_all_actions_without_writes(tmp_path: Path, profile: Path) -> None:
    root = tmp_path / "orders"
    new(root, "--agent", "claude")
    (root / "CLAUDE.md").write_bytes(b"custom instructions")
    (root / GUIDES / "data.md").write_bytes(b"local policy")
    before = snapshot(root)
    command = ["add", "agents", "codex", "claude", "--path", str(root)]
    for args in ([*command, "--dry-run"], command):
        result = CLI.invoke(main, args)
        assert result.exit_code == 1
        assert "Create  AGENTS.md" in result.stdout
        assert "Conflict  CLAUDE.md" in result.stdout
        assert "Conflict  docs/engineering/papilio/guides/data.md" in result.stdout
        assert result.stdout.count("Skip (identical)") == 2
        assert "merge" in result.stderr
        assert snapshot(root) == before


def test_codex_override_remains_intact(tmp_path: Path, profile: Path) -> None:
    root = tmp_path / "orders"
    new(root)
    (root / "AGENTS.override.md").write_bytes(b"personal instructions")
    before = snapshot(root)
    result = CLI.invoke(main, ["add", "agents", "codex", "claude", "--path", str(root)])
    assert result.exit_code == 1
    assert "AGENTS.override.md" in result.stderr
    assert snapshot(root) == before


@pytest.mark.parametrize("collision", ["docs", ".github", "AGENTS.md", "docs/engineering"])
def test_symlink_collision_stays_inside_project(
    tmp_path: Path, profile: Path, collision: str
) -> None:
    root = tmp_path / "orders"
    new(root)
    outside = tmp_path / "outside"
    outside.mkdir()
    path = root / collision
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(outside, target_is_directory=True)
    before = snapshot(root)
    result = CLI.invoke(main, ["add", "agents", "copilot", "codex", "--path", str(root)])
    assert result.exit_code == 1
    assert "Conflict" in result.stdout
    assert path.is_symlink() and snapshot(root) == before
    assert not list(outside.iterdir())


def test_non_directory_and_directory_collisions(tmp_path: Path, profile: Path) -> None:
    root = tmp_path / "orders"
    new(root)
    (root / "docs").write_bytes(b"existing file")
    (root / "CLAUDE.md").mkdir()
    before = snapshot(root)
    result = CLI.invoke(main, ["add", "agents", "codex", "claude", "--path", str(root)])
    assert result.exit_code == 1
    assert result.stdout.count("Conflict") == 4
    assert snapshot(root) == before


def test_existing_invalid_layout_does_not_guess_from_folders(tmp_path: Path, profile: Path) -> None:
    root = tmp_path / "orders"
    new(root)
    manifest = root / "pyproject.toml"
    manifest.write_bytes(manifest.read_bytes().replace(b"modular", b"other"))
    before = snapshot(root)
    result = CLI.invoke(main, ["add", "agents", "cursor", "--path", str(root)])
    assert result.exit_code == 1
    assert "tool.papilio.layout" in result.stderr
    assert snapshot(root) == before


@pytest.mark.parametrize("existing", [True, False])
def test_failure_during_guide_creation_removes_only_new_paths(
    tmp_path: Path, profile: Path, monkeypatch: pytest.MonkeyPatch, existing: bool
) -> None:
    root = tmp_path / "nested" / "orders"
    if existing:
        new(root)
        (root / "docs").mkdir()
        (root / "docs/notes.md").write_bytes(b"keep")
        command = ["add", "agents", "copilot", "claude"]
    else:
        command = ["new", "orders", "--agent", "copilot", "--agent", "claude"]
    before = snapshot(tmp_path)
    original = Path.mkdir

    def fail_guides(
        self: Path, mode: int = 0o777, parents: bool = False, exist_ok: bool = False
    ) -> None:
        if self == root / GUIDES:
            assert (root / "CLAUDE.md").is_file()
            assert (root / ENTRIES["copilot"]).is_file()
            raise OSError("injected failure")
        original(self, mode, parents, exist_ok)

    monkeypatch.setattr(Path, "mkdir", fail_guides)
    result = CLI.invoke(main, [*command, "--path", str(root)])
    assert result.exit_code == 1
    assert "injected failure" in result.stderr
    assert snapshot(tmp_path) == before
