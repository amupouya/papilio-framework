"""Render explicit application wiring for the selected integrations."""

from collections.abc import Mapping, Sequence
from importlib.resources import files
from pathlib import Path
from string import Template
from typing import cast

from . import task_recipes

DEFAULTS: dict[str, dict[str, object]] = {
    "db": {"url": "sqlite+aiosqlite:///./local.db"},
    "ratelimit": {"backend": "memory", "quota": "60/minute"},
    "redis": {"url": "redis://127.0.0.1:6379/0"},
    "cache": {"backend": "memory", "ttl": 300},
    "aiogram": {"platform": "telegram"},
    "aiohttp": {"timeout": 10, "limit": 100, "limit_per_host": 0},
    "httpx": {"timeout": 10, "max_connections": 100, "max_keepalive_connections": 20},
    "grpc": {"target": "localhost:50051", "tls": True},
    "elasticsearch": {"url": "http://127.0.0.1:9200"},
    "typesense": {"url": "http://127.0.0.1:8108", "api_key": ""},
    "neo4j": {"url": "bolt://localhost:7687"},
    "qdrant": {},
    "chroma": {"url": "http://127.0.0.1:8000"},
}


def template(name: str) -> Template:
    path = files("papilio").joinpath("_templates", "integrations", f"{name}.py.tmpl")
    source = path.read_text(encoding="utf-8")
    return Template(source)


def config_type(name: str) -> str:
    name = name.partition("_")[0]
    default = name.capitalize()
    return {
        "ratelimit": "RateLimit",
        "db": "DB",
        "taskiq": "Taskiq",
        "faststream": "FastStream",
    }.get(name, default) + "Config"


def _web_hooks(names: Sequence[str]) -> str:
    lines: list[str] = []
    if "cache" in names:
        lines.extend(
            [
                "        app.add_middleware(",
                "            cache_setup.CacheMiddleware, container=container, "
                "enabled=self.cache is not None",
                "        )",
            ]
        )
    if "ratelimit" in names:
        lines.append("        if self.ratelimit is not None:")
        if "redis" in names:
            lines.extend(
                [
                    '            if self.ratelimit.backend == "redis" and self.redis is not None:',
                    "                ratelimit_redis_setup.setup(app, self.ratelimit, container)",
                    "            else:",
                    "                ratelimit_setup.setup(app, self.ratelimit)",
                ]
            )
        else:
            lines.append("            ratelimit_setup.setup(app, self.ratelimit)")
    return "\n".join(lines) or "        pass"


def installed_source(selected: Sequence[str]) -> str:
    names = sorted(task_recipes.integration_name(key) for key in selected)
    shared = "cache" in names and "redis" in names
    modules = list(names)
    if "redis" in names:
        modules.extend(f"{name}_redis" for name in names if name in {"cache", "ratelimit"})
        modules.sort()
    imports = [f"from .integrations import {name} as {name}_setup" for name in modules]
    fields: list[str] = []
    providers = ["        bindings: list[Provider] = []"]
    for name in names:
        model = f"{name}_setup.{config_type(name)}"
        default = f"Field(default_factory={model})" if name == "db" else "None"
        fields.append(f"    {name}: {model} | None = {default}")
        if name == "ratelimit":
            continue
        providers.append(f"        if self.{name} is not None:")
        if name == "cache":
            providers.extend(
                [
                    '            if self.cache.backend == "memory":',
                    "                bindings.append(cache_setup.provider(self.cache))",
                    "            else:",
                    "                bindings.append(cache_redis_setup.provider("
                    "self.cache, self.redis, name))"
                    if shared
                    else '                raise ValueError("Run papilio add redis first.")',
                ]
            )
        else:
            args = (
                f"self.{name}, roots"
                if name.partition("_")[0] in task_recipes.ENGINES
                else f"self.{name}"
            )
            providers.append(f"            bindings.append({name}_setup.provider({args}))")
    providers.append("        return bindings")
    caching = "cache" in names
    web = _web_hooks(names)
    return template("installed").substitute(
        null_import="" if caching else ", nullcontext",
        field_import="\nfrom pydantic import Field" if "db" in names else "",
        imports="\n" + "\n".join(imports) + "\n" if imports else "",
        fields="\n".join(fields) + "\n" if fields else "",
        providers="\n".join(providers) if names else "        return []",
        web=web,
        command=(
            "        return cache_setup.bind(container, self.cache is not None)"
            if caching
            else "        return nullcontext()"
        ),
    )


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _new(changes: dict[Path, str], path: Path, text: str, *, installed: bool) -> None:
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Expected a regular integration file: {path}")
    if not path.exists():
        changes[path] = text
    elif not installed and _read(path) != text:
        raise ValueError(f"Existing file conflicts with this integration: {path}")


def _check_starter(base: Path, current: Sequence[str]) -> None:
    platform = base / "platform"
    registry = platform / "installed.py"
    if not registry.is_file() or _read(registry) != installed_source(current):
        raise ValueError("Missing or edited platform/installed.py. Compare with a fresh starter.")
    for path, hook in (
        (platform / "config.py", "Integrations"),
        (platform / "providers.py", "integration_providers"),
        (platform / "web.py", "setup_web"),
        (base / "cli/scope.py", "command_context"),
    ):
        if not path.is_file() or hook not in _read(path):
            raise ValueError(f"Missing integration hook in {path.relative_to(base)}.")


def _processes(
    changes: dict[Path, str], base: Path, commands: Mapping[str, str], *, installed: bool
) -> None:
    procfile = base / "cli" / "Procfile"
    before = changes.get(procfile) or _read(procfile)
    text = before
    existing = {line.partition(":")[0].strip(): line for line in text.splitlines()}
    for name, command in commands.items():
        line = f"{name}: {command}"
        if name not in existing:
            text = text.rstrip("\n") + "\n" + line + "\n"
        elif not installed and existing[name] != line:
            raise ValueError(f"Existing Procfile entry for {name}.")
    if text != before:
        changes[procfile] = text


def _worker_files(
    changes: dict[Path, str], base: Path, layout: str, key: str, *, installed: bool
) -> tuple[str, str]:
    name = task_recipes.integration_name(key)
    package = base.name
    engine, _, alias = name.partition("_")
    section = {"faststream": "stream", "aiogram": "bot"}.get(engine, engine)
    example_name = f"health_{alias}" if alias else "health"
    parts = ("health", section, example_name) if layout == "modular" else (section, example_name)
    module = ".".join(parts)
    feature = base / "apps"
    handler = feature.joinpath(*parts).with_suffix(".py")
    directory = handler.parent
    while directory != feature:
        init = directory / "__init__.py"
        if not init.exists():
            changes[init] = ""
        directory = directory.parent
    if name == "aiogram":
        example = template("bot_handler").substitute()
        source = template("aiogram").substitute(handler=module)
        test = template("test_aiogram").substitute(package=package)
        bot = template("bot").substitute()
        _new(changes, base / "cli/bot.py", bot, installed=installed)
        commands = {"bot": f"python -m {package}.cli.bot"}
    else:
        broker = task_recipes.broker_for(key)
        assert broker is not None
        example = task_recipes.handler(broker, package, layout)
        if name == "celery":
            runtime = base / "platform" / "integrations" / "celery_runtime.py"
            content = task_recipes.runtime_source()
            _new(changes, runtime, content, installed=installed)
        source = task_recipes.adapter(broker, section)
        test = task_recipes.test_source(package, broker, f"{package}.apps.{module}", layout)
        commands = {}
        legacy = installed and task_recipes.has_legacy_worker(base, name)
        if broker.worker and not legacy:
            target = base / "platform" / f"{name}.py"
            content = task_recipes.process_source(broker)
            _new(changes, target, content, installed=installed)
            commands = task_recipes.processes(package, broker)
    _new(changes, handler, example, installed=installed)
    if commands:
        _processes(changes, base, commands, installed=installed)
    return source, test


def _redis_pairs(selected: Sequence[str], additions: Sequence[str]) -> list[str]:
    pairs: list[str] = []
    for name in ("cache", "ratelimit"):
        pair = {name, "redis"}
        if pair.issubset(selected) and pair.intersection(additions):
            pairs.append(name)
    return pairs


def integration_files(
    root: Path,
    package: str,
    layout: str,
    current: Sequence[str],
    selected: Sequence[str],
    additions: Sequence[str],
) -> dict[Path, str]:
    base = root / "src" / package
    platform = base / "platform"
    directory = platform / "integrations"
    registry = platform / "installed.py"
    _check_starter(base, current)
    changes: dict[Path, str] = {}
    if selected != current:
        changes[registry] = installed_source(selected)
    tests = root / "tests" / "integration"
    for key in dict.fromkeys(additions):
        name = task_recipes.integration_name(key)
        installed = key in current
        if key == "aiogram" or task_recipes.broker_for(key):
            source, test = _worker_files(changes, base, layout, key, installed=installed)
        else:
            source = template(name).substitute()
            test = ""
            if name in {
                "ratelimit",
                "cache",
                "redis",
                "db",
                "aiohttp",
                "grpc",
                "httpx",
                "qdrant",
            }:
                test = template(f"test_{name}").substitute(package=package)
        _new(changes, directory / f"{name}.py", source, installed=installed)
        if test and tests.is_dir():
            _new(changes, tests / f"test_{name}.py", test, installed=installed)
        if name == "db" and (tests.parent / "unit").is_dir():
            unit = tests.parent / "unit" / "test_database_config.py"
            content = template("test_database_config").substitute(package=package)
            _new(changes, unit, content, installed=installed)
    for name in _redis_pairs(selected, additions):
        installed = name in current and "redis" in current
        shared = template(f"{name}_redis").substitute()
        _new(changes, directory / f"{name}_redis.py", shared, installed=installed)
        if tests.is_dir():
            test = template(f"test_{name}_redis").substitute(package=package)
            _new(changes, tests / f"test_{name}_redis.py", test, installed=installed)
    return changes


def read_selection(settings: Mapping[str, object]) -> list[str]:
    value = settings.get("integrations")
    if not isinstance(value, list):
        raise ValueError(
            "This starter predates optional integrations. Compare platform, cli/scope.py "
            "and [tool.papilio] with a fresh project before adding integrations."
        )
    keys = cast(list[object], value)
    return merge_selection([], keys)


def merge_selection(current: Sequence[str], additions: Sequence[object]) -> list[str]:
    selected: dict[str, str] = {}
    for key in (*current, *additions):
        if not isinstance(key, str) or key not in DEFAULTS and not task_recipes.broker_for(key):
            raise ValueError(f"Unknown integration: {key!r}.")
        name = task_recipes.integration_name(key)
        if selected.setdefault(name, key) != key:
            raise ValueError(
                f"Choose one {name} broker per name. Use --name for a separate worker."
            )
    keys = selected.values()
    return sorted(keys)
