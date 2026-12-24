from collections.abc import Mapping, MutableMapping, MutableSequence, Sequence
from dataclasses import dataclass
from io import StringIO
from math import isfinite
from pathlib import Path
from typing import Protocol, cast

import tomlkit
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap
from ruamel.yaml.error import YAMLError
from tomlkit.items import Array, Table

from .catalog import Capability
from .integrations import (
    DEFAULTS,
    installed_source,
    integration_files,
    merge_selection,
    read_selection,
)
from .layouts import Layout
from .task_recipes import broker_for, has_legacy_worker, integration_name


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


def _config_defaults(package: str, entries: Sequence[Capability]) -> dict[str, dict[str, object]]:
    defaults: dict[str, dict[str, object]] = {}
    for entry in entries:
        key = entry.integration
        broker = broker_for(key)
        if broker:
            defaults[broker.instance] = broker.defaults
            if broker.results:
                defaults[broker.instance]["results"] = {
                    "backend": "redis",
                    "ttl": 3600,
                    "namespace": f"{package}:{broker.instance}",
                }
        elif key:
            defaults[key] = dict(DEFAULTS[key])
    for entry in entries:
        if entry.group in {"cache", "ratelimit"} and entry.name in ("redis", "layered"):
            defaults[entry.group]["backend"] = entry.name
    return defaults


def _config_files(root: Path, package: str, entries: Sequence[Capability]) -> dict[Path, str]:
    defaults = _config_defaults(package, entries)
    changes: dict[Path, str] = {}
    example = root / "config.example.yml"
    original = example.read_text(encoding="utf-8") if example.exists() else ""
    for path in (example, root / "config.yml"):
        text = path.read_text(encoding="utf-8") if path.exists() else original
        yaml, data = _read_yaml(text)
        missing = {key: value for key, value in defaults.items() if key not in data}
        changed = bool(missing)
        data.update(missing)
        for name, options in defaults.items():
            if "results" not in options:
                continue
            existing = data[name]
            if isinstance(existing, CommentedMap) and "results" not in existing:
                existing["results"] = options["results"]
                changed = True
        if changed:
            stream = StringIO()
            yaml.dump(data, stream)
            changes[path] = stream.getvalue()
        elif not path.exists():
            changes[path] = text
    return changes


def plan_add(root: Path, entries: Sequence[Capability]) -> dict[Path, str]:
    manifest = root / "pyproject.toml"
    original = manifest.read_text(encoding="utf-8")
    document = tomlkit.parse(original)
    project = _get(document, "project")
    if not isinstance(project, Table):
        raise ValueError("Expected a [project] table in pyproject.toml.")

    changes: dict[Path, str] = {}
    dependencies = _dependencies(project)
    for entry in entries:
        target = Requirement(entry.requirement)
        _add_requirement(dependencies, target, require_version=entry.mode == "recipe")
        if entry.integration.startswith("celery-"):
            anyio = Requirement("anyio>=4.0,<5")
            _add_requirement(dependencies, anyio, require_version=True)
        if entry.integration == "db":
            sqlite = Requirement("aiosqlite>=0.20,<1")
            _add_requirement(dependencies, sqlite)

    additions = [entry.integration for entry in entries if entry.integration]
    if additions:
        package, settings = project_settings(document)
        current = read_selection(settings)
        selected = merge_selection(current, additions)
        layout = settings.get("layout")
        if not isinstance(layout, str) or layout not in tuple(Layout):
            raise ValueError("tool.papilio.layout must be modular, layered or mvc.")
        files = integration_files(root, package, current, selected, additions)
        changes.update(files)
        settings_files = _config_files(root, package, entries)
        changes.update(settings_files)
        if selected != current:
            document["tool"]["papilio"]["integrations"] = selected
    rendered = tomlkit.dumps(document)
    if rendered != original:
        changes[manifest] = rendered
    return changes


def _check_cache(value: object, redis: object, integrations: Path) -> list[str]:
    if value is None:
        return []
    if not (integrations / "cache.py").is_file():
        return ["config.yml: cache requires papilio add cache."]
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
    if not (integrations / "cache_redis.py").is_file():
        return ["Missing shared cache provider. Run papilio add cache."]
    details = cast(dict[object, object], redis)
    if backend == "layered" and details.get("max_connections") == 1:
        return ["config.yml: layered cache requires redis.max_connections greater than one."]
    return []


def _check_settings(name: str, fields: Mapping[str, object]) -> list[str]:
    issues: list[str] = []
    if name in {"aiohttp", "httpx", "celery"}:
        return _check_pool(name, fields)
    if name == "grpc":
        target = fields.get("target")
        if not isinstance(target, str) or not target.strip():
            issues.append("config.yml: grpc.target must be a non-empty string.")
        tls = fields.get("tls", True)
        if not isinstance(tls, bool):
            issues.append("config.yml: grpc.tls must be a boolean.")
    if name == "ratelimit" and fields.get("backend", "memory") not in ("memory", "redis"):
        issues.append("config.yml: ratelimit.backend must be memory or redis.")
    if name == "aiogram":
        platform = fields.get("platform", "telegram")
        if platform not in ("telegram", "bale", "custom"):
            issues.append("config.yml: aiogram.platform must be telegram, bale or custom.")
    if name == "redis":
        return _check_redis(fields)
    return issues


def _check_pool(name: str, fields: Mapping[str, object]) -> list[str]:
    issues: list[str] = []
    if name == "aiohttp":
        counts = {"limit": 0, "limit_per_host": 0}
        durations = ("timeout", "connect_timeout", "keepalive_timeout")
    elif name == "celery":
        counts = {"broker_pool_limit": 0}
        durations = ("broker_pool_acquire_timeout",)
    else:
        counts = {"max_connections": 1, "max_keepalive_connections": 0}
        durations = ("timeout", "connect_timeout", "pool_timeout", "keepalive_expiry")
    for key, minimum in counts.items():
        value = fields.get(key, minimum)
        if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
            issues.append(f"config.yml: {name}.{key} must be an integer >= {minimum}.")
    for key in durations:
        value = fields.get(key, 1)
        if value is None and key in {
            "connect_timeout",
            "pool_timeout",
            "broker_pool_acquire_timeout",
        }:
            continue
        keepalive = key.startswith("keepalive")
        if not _valid_duration(value, allow_zero=keepalive):
            description = "non-negative" if keepalive else "positive"
            issues.append(f"config.yml: {name}.{key} must be {description}.")
    return issues


def _valid_duration(value: object, *, allow_zero: bool) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return isfinite(value) and (value >= 0 if allow_zero else value > 0)


def _check_redis(fields: Mapping[str, object]) -> list[str]:
    issues: list[str] = []
    for field, minimum in (("max_connections", 1), ("health_check_interval", 0)):
        number = fields.get(field, minimum)
        if field == "max_connections" and number is None:
            continue
        if type(number) is not int or number < minimum:
            issues.append(f"config.yml: redis.{field} must be an integer >= {minimum}.")
    url = fields.get("url")
    if "url" in fields and (not isinstance(url, str) or not url.strip()):
        issues.append("config.yml: redis.url must be a non-empty Redis URL.")
    return issues


def _check_results(key: str, data: Mapping[str, object]) -> list[str]:
    broker = broker_for(key)
    if not broker or not broker.results:
        return []
    name = broker.instance
    section = data.get(name)
    if not isinstance(section, dict):
        return []
    issues: list[str] = []
    redis = data.get("redis")
    if not isinstance(redis, dict):
        issues.append(f"{name} results require enabled Redis.")
    options = cast(Mapping[str, object], section).get("results")
    if not isinstance(options, dict):
        issues.append(f"config.yml: {name}.results must be a mapping.")
        return issues
    settings = cast(Mapping[str, object], options)
    ttl = settings.get("ttl", 3600)
    if settings.get("backend", "redis") != "redis" or type(ttl) is not int or ttl < 1:
        issues.append(f"config.yml: {name}.results requires Redis and a positive TTL.")
    return issues


def doctor(root: Path) -> list[str]:
    manifest = (root / "pyproject.toml").read_text(encoding="utf-8")
    document = tomlkit.parse(manifest)
    package, settings = project_settings(document)
    selected = read_selection(settings)
    base = root / "src" / package
    integrations = base / "platform" / "integrations"
    active = root / "config.yml"
    if not active.is_file():
        return ["config.yml is missing. Copy config.example.yml to restore local settings."]
    source = active.read_text(encoding="utf-8")
    _, data = _read_yaml(source)
    cache = data.get("cache")
    redis = data.get("redis")
    issues = _check_cache(cache, redis, integrations)
    quota = data.get("ratelimit")
    quota_fields: Mapping[str, object] = (
        cast(Mapping[str, object], quota) if isinstance(quota, dict) else {}
    )
    if quota_fields.get("backend") == "redis":
        if not isinstance(redis, dict) or not (integrations / "ratelimit_redis.py").is_file():
            issues.append("Shared quotas require papilio add ratelimit redis and enabled Redis.")
    registry = integrations.parent / "installed.py"
    if not registry.is_file() or registry.read_text(encoding="utf-8") != installed_source(selected):
        issues.append("platform/installed.py does not match the selected integrations.")
    for key in selected:
        name = integration_name(key)
        if not (integrations / f"{name}.py").is_file():
            issues.append(
                f"Missing integration file for {name}. Run papilio add integration {key}."
            )
        problems = _check_results(key, data)
        issues.extend(problems)
        missing = _check_worker_files(base, key)
        issues.extend(missing)
        errors = _check_section(name, data)
        issues.extend(errors)
    return issues


def _check_worker_files(base: Path, key: str) -> list[str]:
    broker = broker_for(key)
    if broker is None:
        return []
    paths: list[Path] = []
    legacy = has_legacy_worker(base, broker.instance)
    if broker.worker and not legacy:
        paths.append(Path("platform") / f"{broker.instance}.py")
    if legacy and broker.engine == "taskiq":
        scheduler = Path("cli/taskiq_scheduler.py")
        paths.append(scheduler)
    if broker.engine == "celery":
        runtime = Path("platform/integrations/celery_runtime.py")
        paths.append(runtime)
    return [
        f"Missing {path}. Run papilio add integration {key}."
        for path in paths
        if not (base / path).is_file()
    ]


def _check_section(name: str, data: Mapping[str, object]) -> list[str]:
    if name not in data:
        return [f"config.yml: {name} is missing."]
    fields = data[name]
    if fields is None:
        return []
    if not isinstance(fields, dict):
        return [f"config.yml: {name} must be a mapping or null."]
    options = cast(Mapping[str, object], fields)
    return _check_settings(name, options)
