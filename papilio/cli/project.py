import ast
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


def _add_requirement(
    dependencies: MutableSequence[str], target: Requirement, *, require_version: bool = False
) -> None:
    distribution = canonicalize_name(target.name)
    for index, value in enumerate(dependencies):
        current = Requirement(value)
        if canonicalize_name(current.name) == distribution and current.marker is None:
            if require_version:
                if current.url is not None or any(
                    pin.operator in {"==", "==="}
                    and not pin.version.endswith(".*")
                    and not target.specifier.contains(pin.version, prereleases=True)
                    for pin in current.specifier
                ):
                    raise ValueError(f"{target.name} requires {target.specifier}; found {current}.")
                current.specifier &= target.specifier
            elif current.extras.issuperset(target.extras):
                return
            current.extras.update(target.extras)
            if Requirement(value) != current:
                dependencies[index] = str(current)
            return
    text = str(target)
    dependencies.append(text)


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
    source_text = manifest.read_text(encoding="utf-8")
    document = tomlkit.parse(source_text)
    package, settings = project_settings(document)
    value = settings.get("layout")
    if not isinstance(value, str) or value not in tuple(Layout):
        raise ValueError("tool.papilio.layout must be modular, layered or mvc.")
    project = _get(document, "project")
    name = _get(project, "name") if isinstance(project, Table) else None
    if not isinstance(name, str) or not name:
        raise ValueError("Expected project.name in pyproject.toml.")
    layout = Layout(value)
    return Starter(name=name, package=package, layout=layout)


def _read_yaml(text: str) -> tuple[_Yaml, MutableMapping[str, object]]:
    parser = YAML()
    yaml = cast(_Yaml, parser)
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


def _add_config(text: str, section: str, defaults: Mapping[str, object]) -> str:
    yaml, data = _read_yaml(text)
    if section in data:
        return text
    data[section] = dict(defaults)
    stream = StringIO()
    yaml.dump(data, stream)
    return stream.getvalue()


def _source(path: Path) -> ast.Module:
    if not path.is_file():
        raise ValueError(f"Missing starter file {path}.")
    text = path.read_text(encoding="utf-8")
    try:
        filename = str(path)
        return ast.parse(text, filename=filename)
    except SyntaxError as exc:
        raise ValueError(f"Cannot read {path.name} at line {exc.lineno}.") from exc


def _check_cache_hooks(platform: Path) -> None:
    """Check the starter without importing application code or rewriting it."""
    config = _source(platform / "config.py")
    fields = {
        field.target.id
        for model in config.body
        if isinstance(model, ast.ClassDef) and model.name == "Config"
        for field in model.body
        if isinstance(field, ast.AnnAssign) and isinstance(field.target, ast.Name)
    }
    if "cache" not in fields:
        raise ValueError("Update platform/config.py with the current starter's Config.cache field.")
    for path in (platform / "web.py", platform.parent / "cli/scope.py"):
        module = _source(path)
        if not any(
            isinstance(node, ast.Call)
            and (
                isinstance(node.func, ast.Name)
                and node.func.id == "resolve_cache"
                or isinstance(node.func, ast.Attribute)
                and node.func.attr == "resolve_cache"
            )
            for node in ast.walk(module)
        ):
            raise ValueError(
                f"Update {path.parent.name}/{path.name} with the starter's cache binding."
            )


def _combined_adapter(path: Path) -> bool:
    """Earlier starters supplied both providers in cache.py."""
    if not path.is_file():
        return False
    module = _source(path)
    return any(
        isinstance(node, ast.ImportFrom) and node.module == "papilio_cache.redis"
        for node in module.body
    )


def _integration_files(root: Path, package: str, group: str) -> dict[Path, str]:
    directory = root / "src" / package / "platform" / "integrations"
    if not (directory / "__init__.py").is_file():
        raise ValueError("The starter is missing platform/integrations/__init__.py.")

    templates = files("papilio").joinpath("_templates", "integrations")
    changes: dict[Path, str] = {}
    adapter = directory / f"{group}.py"
    if not adapter.exists():
        changes[adapter] = templates.joinpath(f"{group}.py.tmpl").read_text(encoding="utf-8")
    cache = directory / "cache.py"
    if group == "cache":
        _check_cache_hooks(directory.parent)
    other = "redis" if group == "cache" else "cache"
    shared = directory / "cache_redis.py"
    if (
        (directory / f"{other}.py").is_file()
        and not shared.exists()
        and not _combined_adapter(cache)
    ):
        changes[shared] = templates.joinpath("cache_redis.py.tmpl").read_text(encoding="utf-8")
    test = root / "tests" / "integration" / f"test_{group}.py"
    if test.parent.is_dir() and not test.exists():
        source = templates.joinpath(f"test_{group}.py.tmpl").read_text(encoding="utf-8")
        template = Template(source)
        changes[test] = template.substitute(package=package)

    defaults: dict[str, object]
    if group == "redis":
        defaults = {"url": "redis://127.0.0.1:6379/0"}
    else:
        defaults = {"backend": "memory", "ttl": 300}
    example = root / "config.example.yml"
    active = root / "config.yml"
    original_example = example.read_text(encoding="utf-8") if example.exists() else ""
    for path in (example, active):
        old = path.read_text(encoding="utf-8") if path.exists() else original_example
        new = _add_config(old, group, defaults)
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
        target = Requirement(entry.requirement)
        _add_requirement(
            dependencies, target, require_version=entry.group == "cache" and entry.mode == "recipe"
        )

    changes: dict[Path, str] = {}
    rendered = tomlkit.dumps(document)
    if rendered != original:
        changes[manifest] = rendered
    for entry in entries:
        if entry.mode == "recipe":
            package, _ = project_settings(document)
            additions = _integration_files(root, package, entry.group)
            changes.update(additions)
    return changes


def _check_cache(value: object, redis: object, integrations: Path) -> list[str]:
    if value is None:
        return []
    if not (integrations / "cache.py").is_file():
        return ["config.yml: cache requires papilio add cache."]
    try:
        _check_cache_hooks(integrations.parent)
    except ValueError as exc:
        return [str(exc)]
    if not isinstance(value, dict):
        return ["config.yml: cache must be a mapping or null."]
    options = cast(dict[object, object], value)
    backend = options.get("backend", "memory")
    if backend not in ("memory", "redis", "layered"):
        return ["config.yml: cache.backend must be memory, redis or layered."]
    for name in ("ttl", "local_ttl", "max_entries"):
        number = options.get(name, 1)
        if type(number) is not int or number < 1:
            return [f"config.yml: cache.{name} must be a positive integer."]
    namespace = options.get("namespace")
    if namespace is not None and (not isinstance(namespace, str) or not namespace):
        return ["config.yml: cache.namespace must be a non-empty string or null."]
    if backend == "memory":
        return []
    if not isinstance(redis, dict) or not (integrations / "redis.py").is_file():
        return ["config.yml: shared cache requires papilio add redis and enabled redis settings."]
    if not (integrations / "cache_redis.py").is_file() and not _combined_adapter(
        integrations / "cache.py"
    ):
        return ["Missing shared cache provider. Run papilio add cache."]
    details = cast(dict[object, object], redis)
    if backend == "layered" and details.get("max_connections") == 1:
        return ["config.yml: layered cache requires redis.max_connections greater than one."]
    return []


def doctor(root: Path) -> list[str]:
    path = root / "pyproject.toml"
    manifest = path.read_text(encoding="utf-8")
    document = tomlkit.parse(manifest)
    package, _ = project_settings(document)
    integrations = root / "src" / package / "platform" / "integrations"
    active = root / "config.yml"
    if not active.is_file():
        return ["config.yml is missing. Copy config.example.yml to restore local settings."]
    text = active.read_text(encoding="utf-8")
    _, data = _read_yaml(text)
    redis = data.get("redis")
    cache = data.get("cache")
    issues = _check_cache(cache, redis, integrations)
    if "redis" not in data and (integrations / "redis.py").is_file():
        issues.append("config.yml: redis is missing.")
    if redis is None:
        return issues
    if not isinstance(redis, dict):
        return [*issues, "config.yml: redis must be a mapping or null."]
    details = cast(dict[object, object], redis)
    for field, minimum in (("max_connections", 1), ("health_check_interval", 0)):
        number = details.get(field, minimum)
        if field == "max_connections" and number is None:
            continue
        if type(number) is not int or number < minimum:
            issues.append(f"config.yml: redis.{field} must be an integer >= {minimum}.")
    url = details.get("url")
    if "url" in details and (not isinstance(url, str) or not url.strip()):
        issues.append("config.yml: redis.url must be a non-empty Redis URL.")
    return issues
