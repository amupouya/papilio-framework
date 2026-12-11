from collections.abc import Mapping, MutableMapping, MutableSequence, Sequence
from dataclasses import dataclass
from importlib.resources import files
from io import StringIO
from pathlib import Path
from string import Template
from typing import Protocol, cast

import tomlkit
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap
from ruamel.yaml.error import YAMLError
from tomlkit.items import Array, Table

from .catalog import Capability
from .layouts import Layout


class _Yaml(Protocol):
    preserve_quotes: bool

    def indent(self, *, mapping: int, sequence: int, offset: int) -> None: ...
    def load(self, stream: str) -> object: ...
    def dump(self, data: object, stream: StringIO) -> None: ...


def _get(mapping: Mapping[str, object], key: str) -> object:
    return mapping.get(key)


def _dependencies(project: Table) -> MutableSequence[str]:
    if "dependencies" not in project:
        project["dependencies"] = tomlkit.array()
    dependencies = project["dependencies"]
    if not isinstance(dependencies, Array):
        raise ValueError("project.dependencies must be a TOML array.")
    return cast(MutableSequence[str], dependencies)


def _add_requirement(dependencies: MutableSequence[str], target: Requirement) -> None:
    distribution = canonicalize_name(target.name)
    for index, value in enumerate(dependencies):
        current = Requirement(value)
        if canonicalize_name(current.name) == distribution and current.marker is None:
            if current.extras.issuperset(target.extras):
                return
            current.extras.update(target.extras)
            dependencies[index] = str(current)
            return
    dependencies.append(str(target))


def project_settings(document: tomlkit.TOMLDocument) -> tuple[str, Mapping[str, object]]:
    tool = _get(document, "tool")
    config = _get(tool, "papilio") if isinstance(tool, Table) else None
    if not isinstance(config, Table):
        raise ValueError("Expected the generated [tool.papilio] table in pyproject.toml.")
    package = _get(config, "package")
    if not isinstance(package, str) or not package.isidentifier():
        raise ValueError("Expected the generated [tool.papilio] package setting in pyproject.toml.")
    return package, config


@dataclass(frozen=True, slots=True)
class Starter:
    name: str
    package: str
    layout: Layout


def read_starter(root: Path) -> Starter:
    manifest = root / "pyproject.toml"
    document = tomlkit.parse(manifest.read_text(encoding="utf-8"))
    package, settings = project_settings(document)
    value = settings.get("layout")
    if not isinstance(value, str) or value not in tuple(Layout):
        raise ValueError("tool.papilio.layout must be modular, layered or mvc.")
    project = _get(document, "project")
    name = _get(project, "name") if isinstance(project, Table) else None
    if not isinstance(name, str) or not name:
        raise ValueError("Expected project.name in pyproject.toml.")
    return Starter(name=name, package=package, layout=Layout(value))


def _read_yaml(text: str) -> tuple[_Yaml, MutableMapping[str, object]]:
    yaml = cast(_Yaml, YAML())
    yaml.preserve_quotes = True
    yaml.indent(mapping=2, sequence=4, offset=2)
    try:
        raw = yaml.load(text)
    except YAMLError as exc:
        raise ValueError("Invalid YAML in the project configuration.") from exc
    if raw is None:
        return yaml, CommentedMap()
    if not isinstance(raw, CommentedMap):
        raise ValueError("Expected a mapping in the project configuration.")
    return yaml, cast(MutableMapping[str, object], raw)


def _add_redis_config(text: str) -> str:
    yaml, data = _read_yaml(text)
    if "redis" in data:
        return text
    data["redis"] = {"url": "redis://127.0.0.1:6379/0"}
    stream = StringIO()
    yaml.dump(data, stream)
    return stream.getvalue()


def _redis_files(root: Path, package: str) -> dict[Path, str]:
    adapter = root / "src" / package / "platform" / "integrations" / "redis.py"
    if not adapter.with_name("__init__.py").is_file():
        raise ValueError("The starter is missing platform/integrations/__init__.py.")

    templates = files("papilio").joinpath("_templates", "integrations")
    changes: dict[Path, str] = {}
    if not adapter.exists():
        changes[adapter] = templates.joinpath("redis.py.tmpl").read_text(encoding="utf-8")
    test = root / "tests" / "integration" / "test_redis.py"
    if test.parent.is_dir() and not test.exists():
        source = templates.joinpath("test_redis.py.tmpl").read_text(encoding="utf-8")
        changes[test] = Template(source).substitute(package=package)
    example = root / "config.example.yml"
    active = root / "config.yml"
    original_example = example.read_text(encoding="utf-8") if example.exists() else ""
    for path in (example, active):
        old = path.read_text(encoding="utf-8") if path.exists() else original_example
        new = _add_redis_config(old)
        if not path.exists() or old != new:
            changes[path] = new
    return changes


def plan_add(root: Path, entries: Sequence[Capability]) -> dict[Path, str]:
    manifest = root / "pyproject.toml"
    original = manifest.read_text(encoding="utf-8")
    document = tomlkit.parse(original)
    project = _get(document, "project")
    if not isinstance(project, Table):
        raise ValueError("Expected a [project] table in pyproject.toml.")

    dependencies = _dependencies(project)
    for entry in entries:
        _add_requirement(dependencies, Requirement(entry.requirement))

    changes: dict[Path, str] = {}
    rendered = tomlkit.dumps(document)
    if rendered != original:
        changes[manifest] = rendered
    if any(entry.group == "redis" and entry.mode == "recipe" for entry in entries):
        package, _ = project_settings(document)
        changes.update(_redis_files(root, package))
    return changes


def doctor(root: Path) -> list[str]:
    path = root / "pyproject.toml"
    document = tomlkit.parse(path.read_text(encoding="utf-8"))
    package, _ = project_settings(document)
    adapter = root / "src" / package / "platform" / "integrations" / "redis.py"
    if not adapter.exists():
        return []
    active = root / "config.yml"
    if not active.is_file():
        return ["config.yml is missing. Copy config.example.yml to restore local settings."]
    _, data = _read_yaml(active.read_text(encoding="utf-8"))
    if "redis" not in data:
        return ["config.yml: redis is missing."]
    redis = data.get("redis")
    if redis is None:
        return []
    if not isinstance(redis, dict):
        return ["config.yml: redis must be a mapping or null."]
    details = cast(dict[object, object], redis)
    url = details.get("url")
    if "url" in details and (not isinstance(url, str) or not url.strip()):
        return ["config.yml: redis.url must be a non-empty Redis URL."]
    return []
