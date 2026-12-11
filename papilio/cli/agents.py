from collections.abc import Sequence
from hashlib import sha256
from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path
from string import Template

from .agent_tools import AgentTool
from .project import read_starter

_TARGETS = ("codex", "claude", "copilot", "cursor", "gemini", "windsurf")
_INSTRUCTIONS = {
    "claude": ("CLAUDE.md", "@AGENTS.md\n"),
    "copilot": (
        ".github/copilot-instructions.md",
        "Follow the project instructions in AGENTS.md and guides/papilio/README.md.\n",
    ),
    "cursor": (
        ".cursor/rules/papilio.mdc",
        "---\ndescription: Papilio project guidance\nalwaysApply: true\n---\n\n"
        "Read AGENTS.md and follow the relevant guide under guides/papilio/.\n",
    ),
    "gemini": ("GEMINI.md", "@./AGENTS.md\n"),
    "windsurf": (
        ".windsurf/rules/papilio.md",
        "---\ntrigger: always_on\n---\n\n"
        "Follow AGENTS.md and the relevant guide under guides/papilio/.\n",
    ),
}
_SKILL_DIRS = {
    "generic": ".agents/skills",
    "codex": ".agents/skills",
    "claude": ".claude/skills",
    "copilot": ".github/skills",
    "cursor": ".cursor/skills",
    "gemini": ".gemini/skills",
    "windsurf": ".windsurf/skills",
}
# Recognize the bundled Graphify skill that used the executable on PATH.
_LEGACY_GRAPHIFY_SKILL = "fb4eb06daab1ad412f9cbcca1f95ba3c117f446673aee77faf27ee1d3130f23d"


def _copy_guides(source: Traversable, target: Path) -> dict[Path, str]:
    files_to_copy: dict[Path, str] = {}
    for entry in sorted(source.iterdir(), key=lambda item: item.name):
        path = target / entry.name
        if entry.is_dir():
            files_to_copy.update(_copy_guides(entry, path))
        else:
            files_to_copy[path] = entry.read_text(encoding="utf-8")
    return files_to_copy


def _targets(selected: Sequence[str]) -> Sequence[str]:
    if not selected or tuple(selected) == ("all",):
        return _TARGETS
    unknown = [target for target in selected if target != "generic" and target not in _TARGETS]
    if unknown:
        names = ", ".join(unknown)
        available = ", ".join(_TARGETS)
        raise ValueError(f"Unknown agent: {names}. Choose from {available}, generic or all.")
    return selected


def plan_agents(root: Path, selected: Sequence[str]) -> tuple[dict[Path, str], list[Path]]:
    targets = _targets(selected)
    starter = read_starter(root)
    source = files("papilio").joinpath("_templates", "agents")
    agent = Template(source.joinpath("AGENTS.md.tmpl").read_text(encoding="utf-8"))
    rendered = agent.substitute(package=starter.package, layout=starter.layout.value)
    output = {root / "AGENTS.md": rendered}
    output.update(_copy_guides(source.joinpath("guides"), root / "guides" / "papilio"))
    output.update(_copy_guides(source.joinpath("standards"), root / "guides" / "standards"))

    for target in targets:
        if target in _INSTRUCTIONS:
            filename, text = _INSTRUCTIONS[target]
            output[root / filename] = text
        output.update(_copy_guides(source.joinpath("skills"), root / _SKILL_DIRS[target]))

    changes: dict[Path, str] = {}
    present: list[Path] = []
    for path, content in output.items():
        if path.exists() or path.is_symlink():
            present.append(path)
        else:
            changes[path] = content
    return changes, present


def plan_tool_skills(
    root: Path, tools: Sequence[AgentTool], agents: Sequence[str]
) -> tuple[dict[Path, str], dict[Path, str], list[Path]]:
    source = files("papilio").joinpath("_templates", "agents", "optional")
    output: dict[Path, str] = {}
    for target in _targets(agents) if agents else ():
        for tool in tools:
            skill = source.joinpath(f"papilio-{tool}")
            output.update(_copy_guides(skill, root / _SKILL_DIRS[target] / skill.name))

    changes: dict[Path, str] = {}
    updates: dict[Path, str] = {}
    present: list[Path] = []
    for path, content in output.items():
        if (
            path.parent.name == "papilio-graphify"
            and path.is_file()
            and not path.is_symlink()
            and sha256(path.read_text(encoding="utf-8").encode()).hexdigest()
            == _LEGACY_GRAPHIFY_SKILL
        ):
            updates[path] = content
        elif path.exists() or path.is_symlink():
            present.append(path)
        else:
            changes[path] = content
    return changes, updates, present
