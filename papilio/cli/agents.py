"""Plan project-owned instruction files from an explicitly selected local profile."""

from collections.abc import Sequence
from os import getenv
from pathlib import Path

from .layouts import Layout

_ENTRIES = {
    "codex": "AGENTS.md",
    "generic": "AGENTS.md",
    "claude": "CLAUDE.md",
    "gemini": "GEMINI.md",
    "copilot": ".github/copilot-instructions.md",
    "cursor": "AGENTS.md",
    "windsurf": "AGENTS.md",
}
_GUIDES = ("data.md", "execution.md", "review.md")
_GUIDE_DIR = "docs/engineering/papilio/guides"


def new_agents(agents: list[str] | None, *, disabled: bool) -> list[str]:
    if disabled:
        if agents:
            raise ValueError("Choose either --agent or --no-agents.")
        return []
    if agents:
        return agents
    selection = getenv("PAPILIO_AGENTS", "")
    return [name.strip() for name in selection.split(",") if name.strip()]


def _profile_file(profile: Path, relative: str) -> str:
    path = profile / relative
    if not path.resolve().is_relative_to(profile):
        raise ValueError(f"Expected a file inside the Papilio profile: {path}")
    if not path.is_file():
        raise ValueError(f"Missing or invalid Papilio profile file: {path}")
    if not path.stat().st_mode & 0o444:
        raise PermissionError(f"Unreadable Papilio profile file: {path}")
    data = path.read_bytes()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Invalid UTF-8 in {path} at byte {exc.start}.") from exc
    if not text.strip():
        raise ValueError(f"Blank Papilio profile file: {path}")
    return text


def agent_files(root: Path, layout: Layout, agents: Sequence[str]) -> dict[Path, str]:
    if not agents:
        return {}
    unknown = [name for name in agents if name not in _ENTRIES]
    if unknown:
        supported = ", ".join(_ENTRIES)
        raise ValueError(f"Unknown agent {unknown[0]!r}. Supported agents: {supported}.")

    source = getenv("PAPILIO_STANDARDS_DIR", "")
    checkout = Path(source)
    if not checkout.is_absolute() or not checkout.is_dir():
        raise ValueError("Set PAPILIO_STANDARDS_DIR to an existing absolute standards directory.")
    checkout = checkout.resolve()
    profile = (checkout / "profiles" / "papilio").resolve()
    if not profile.is_relative_to(checkout):
        raise ValueError("Expected profiles/papilio inside PAPILIO_STANDARDS_DIR.")
    core = _profile_file(profile, "core.md")
    placement = _profile_file(profile, f"layouts/{layout.value}.md")
    body = f"{core.strip()}\n\n{placement.strip()}\n"
    encoded = body.encode("utf-8")
    if len(encoded) >= 4096:
        raise ValueError(
            f"core.md and layouts/{layout.value}.md must total under 4096 UTF-8 bytes."
        )

    files = {root / entry: body for name, entry in _ENTRIES.items() if name in agents}
    for topic in _GUIDES:
        files[root / _GUIDE_DIR / topic] = _profile_file(profile, f"guides/{topic}")
    return files


def _action(root: Path, path: Path, text: str) -> str:
    directory = root
    for part in path.relative_to(root).parts[:-1]:
        directory /= part
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            return "Conflict"
    if path.is_symlink():
        return "Conflict"
    if not path.exists():
        return "Create"
    if path.is_file() and path.read_bytes() == text.encode("utf-8"):
        return "Skip (identical)"
    return "Conflict"


def agent_actions(root: Path, files: dict[Path, str], agents: Sequence[str]) -> dict[Path, str]:
    if root.is_symlink():
        raise ValueError(f"Expected a regular project directory: {root}")
    actions = {path: _action(root, path, text) for path, text in files.items()}
    override = root / "AGENTS.override.md"
    if "codex" in agents and (override.exists() or override.is_symlink()):
        actions[override] = "Conflict"
    return actions
