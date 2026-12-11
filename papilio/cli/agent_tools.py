from collections.abc import Callable, MutableSequence, Sequence
from enum import StrEnum
from os import environ, name
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from typing import cast
from venv import EnvBuilder

import tomlkit
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from tomlkit.items import Array, Table


class AgentTool(StrEnum):
    GRAPHIFY = "graphify"
    AST_GREP = "ast-grep"


_REQUIREMENTS = {
    AgentTool.GRAPHIFY: "graphifyy>=0.9.118,<0.10",
    AgentTool.AST_GREP: "ast-grep-cli>=0.51.3,<0.52",
}


def plan_tool_groups(manifest: str, tools: Sequence[AgentTool]) -> str:
    document = tomlkit.parse(manifest)
    if "dependency-groups" not in document:
        document["dependency-groups"] = tomlkit.table()
    groups = document["dependency-groups"]
    if not isinstance(groups, Table):
        raise ValueError("Expected a [dependency-groups] table in pyproject.toml.")
    for tool in tools:
        if tool not in groups:
            groups[tool] = tomlkit.array()
        dependencies = groups[tool]
        if not isinstance(dependencies, Array):
            raise ValueError(f"Expected dependency-groups.{tool} to be a TOML array.")
        entries = cast(MutableSequence[object], dependencies)
        requirement = _REQUIREMENTS[tool]
        package = canonicalize_name(Requirement(requirement).name)
        if not any(
            canonicalize_name(Requirement(entry).name) == package
            for entry in entries
            if isinstance(entry, str)
        ):
            entries.append(requirement)
    return tomlkit.dumps(document)


def _bin(root: Path) -> Path:
    return root / ".papilio" / "tools" / ("Scripts" if name == "nt" else "bin")


def _executable(root: Path, tool: AgentTool) -> Path:
    return _bin(root) / (f"{tool}.exe" if name == "nt" else tool.value)


def install_agent_tools(
    root: Path, tools: Sequence[AgentTool], manifest: str, advance: Callable[[str], None]
) -> str:
    bin_dir = _bin(root)
    python = bin_dir / ("python.exe" if name == "nt" else "python")
    pip_script = bin_dir / ("pip.exe" if name == "nt" else "pip")
    if not python.is_file() or not pip_script.is_file():
        EnvBuilder(with_pip=True).create(bin_dir.parent)

    pip = [str(python), "-m", "pip", "--disable-pip-version-check", "install", "--quiet"]
    bootstrap = run(
        [*pip, "pip>=25.1"], cwd=root, check=True, capture_output=True, text=True, errors="replace"
    )
    advance("Installing tool packages")
    # Install against the candidate manifest. A failed install leaves the
    # project's declared dependencies and agent files available for retry.
    with TemporaryDirectory(prefix="papilio-agent-") as directory:
        candidate = Path(directory) / "pyproject.toml"
        candidate.write_text(manifest, encoding="utf-8")
        groups = [arg for tool in tools for arg in ("--group", f"{candidate}:{tool}")]
        installed = run(
            [*pip, *groups], cwd=root, check=True, capture_output=True, text=True, errors="replace"
        )
    for tool in tools:
        if not _executable(root, tool).is_file():
            raise ValueError(f"The {tool} dependency group did not install its executable.")
    return "\n".join(
        part.strip()
        for part in (bootstrap.stdout, bootstrap.stderr, installed.stdout, installed.stderr)
        if part.strip()
    )


def run_agent_tool(root: Path, tool: AgentTool, args: Sequence[str]) -> int:
    executable = _executable(root, tool)
    if not executable.is_file():
        raise ValueError(f"{tool} is missing. Run papilio add tool {tool}.")
    env = {**environ, "GRAPHIFY_NO_AUTO_REFRESH": "1"} if tool is AgentTool.GRAPHIFY else None
    code = run([str(executable), *args], cwd=root, env=env, check=False).returncode
    return code if code >= 0 else 128 - code
