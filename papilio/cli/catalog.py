from dataclasses import dataclass, replace
from typing import Literal

from .task_recipes import BROKERS, ENGINES, broker_for

Mode = Literal["bundled", "dependency", "recipe"]


@dataclass(frozen=True, slots=True)
class Capability:
    group: str
    name: str
    requirement: str
    description: str
    mode: Mode = "dependency"
    integration: str = ""


def _extras(
    group: str, package: str, version: str, options: tuple[str, ...] | dict[str, str]
) -> tuple[Capability, ...]:
    if isinstance(options, tuple):
        options = dict.fromkeys(options, f"{package} extra")
    return tuple(
        Capability(group, extra, f"{package}[{extra}]{version}", description)
        for extra, description in options.items()
    )


_TOOLS = "papilio-tools>=0.4.0,<0.5"
_PACKAGES = (
    Capability(
        "tools", "discovery", _TOOLS, "Find files, modules and providers at startup.", "bundled"
    ),
    Capability(
        "tools",
        "thread",
        _TOOLS,
        "Blocking I/O via thread.run from papilio_tools.asyncio.",
        "bundled",
    ),
    Capability(
        "tools", "mapper", _TOOLS, "Prepare reusable conversions with mapper.to.", "bundled"
    ),
    Capability("tools", "seq", _TOOLS, "Chunk, deduplicate or window lazy iterables.", "bundled"),
    Capability(
        "tools",
        "validators",
        _TOOLS,
        "Validate values and match rows to requested keys.",
        "bundled",
    ),
    Capability(
        "tools",
        "settings",
        "papilio-tools[settings-dishka,settings-yaml]>=0.4.0,<0.5",
        "Typed settings, YAML and Dishka.",
    ),
    *_extras(
        "tools",
        "papilio-tools",
        ">=0.4.0,<0.5",
        {
            "process": "Add process.isolated for abrupt cancellation. Basic pools are bundled.",
            "numeric": "Use numeric.array for typed buffers and native math.",
            "wings": "Accelerate 64-bit integer buffers. Basic wings.query is bundled.",
        },
    ),
    Capability(
        "redis",
        "client",
        "papilio-redis[dishka]>=0.1.0,<0.2",
        "Wire an app-scoped Client for Redis or Valkey stores and coordination.",
        "recipe",
        "redis",
    ),
    *_extras(
        "redis",
        "papilio-redis",
        ">=0.1.0,<0.2",
        {"models": "Add Pydantic support for store.JsonCodec and store.Json."},
    ),
    Capability(
        "ratelimit",
        "memory",
        "papilio-api[fastapi-rate-limit]>=0.2.0,<0.3",
        "Limit HTTP requests by client address in one process.",
        "recipe",
        "ratelimit",
    ),
    Capability(
        "ratelimit",
        "redis",
        "papilio-api[rate-limit-redis]>=0.2.0,<0.3",
        "Share HTTP quotas through the application Redis client.",
        "recipe",
    ),
    Capability("api", "fastapi", "papilio-api[fastapi-dishka]>=0.2.0,<0.3", "FastAPI with Dishka."),
    Capability(
        "api", "litestar", "papilio-api[litestar-dishka]>=0.2.0,<0.3", "Litestar with Dishka."
    ),
    *_extras(
        "api",
        "papilio-api",
        ">=0.1.4,<0.2",
        (
            "rate-limit",
            "rate-limit-redis",
            "msgspec",
            "pydantic",
            "fastapi-cli",
            "fastapi-cursor",
            "fastapi-rate-limit",
            "litestar-cli",
            "litestar-cursor",
            "litestar-rate-limit",
            "litestar-telemetry",
        ),
    ),
    Capability(
        "db",
        "sqlalchemy",
        "papilio-db[sqlalchemy-dishka]>=6.0.2,<7",
        "SQLAlchemy engine, sessions and local SQLite.",
        "recipe",
        "db",
    ),
    Capability(
        "aiogram",
        "client",
        "aiogram>=3.20,<4",
        "Create Telegram, Bale or custom Bot API clients with runtime credentials.",
        "recipe",
        "aiogram",
    ),
    Capability(
        "aiohttp",
        "client",
        "aiohttp>=3.12,<4",
        "Share a ClientSession across requests.",
        "recipe",
        "aiohttp",
    ),
    Capability(
        "httpx", "client", "httpx>=0.29,<1", "Share an HTTPX AsyncClient.", "recipe", "httpx"
    ),
    Capability(
        "grpc",
        "client",
        "grpcio>=1.70,<2",
        "Inject a TLS grpc.aio.Channel into stubs.",
        "recipe",
        "grpc",
    ),
    Capability("db", "tortoise", "papilio-db[tortoise-dishka]>=6.0.2,<7", "Tortoise ORM."),
    Capability("db", "oxyde", "papilio-db[oxyde-dishka]>=6.0.2,<7", "Oxyde."),
    *_extras(
        "db",
        "papilio-db",
        ">=6.0.2,<7",
        (
            "sqlalchemy-alembic",
            "sqlalchemy-geo",
            "sqlalchemy-pgvector",
        ),
    ),
    Capability(
        "cache",
        "app",
        "papilio-cache[dishka,memory]>=0.1.1,<0.2",
        "Wire cache decorators with a memory backend. Add redis for shared caching.",
        "recipe",
        "cache",
    ),
    *_extras(
        "cache",
        "papilio-cache",
        ">=0.1.1,<0.2",
        {
            "memory": "Cache values or memoize calls within one process.",
            "redis": "Share entries across workers with RedisCache.",
            "redis-json": "Encode typed values with the Redis JSON codec.",
            "layered": "Keep a bounded local tier over shared Redis.",
            "dishka": "Register an existing backend through CacheProvider.",
        },
    ),
    Capability(
        "search",
        "elasticsearch",
        "papilio-search[elasticsearch-dishka]>=0.1.2,<0.2",
        "Elasticsearch with Dishka.",
    ),
    Capability(
        "search",
        "typesense",
        "papilio-search[typesense-dishka]>=0.1.2,<0.2",
        "Typesense with Dishka.",
    ),
    *_extras("search", "papilio-search", ">=0.1.2,<0.2", ("elasticsearch-discovery",)),
    *_extras(
        "vector",
        "papilio-vector",
        ">=0.1.0,<0.2",
        {
            "chroma": "Query Chroma records with embeddings and metadata filters.",
            "qdrant": "Query Qdrant points, named vectors and hybrid rankings.",
            "dishka": "Inject collections alongside the selected vector backend.",
        },
    ),
    *_extras(
        "graph",
        "papilio-graph",
        ">=0.1.1,<0.2",
        {
            "algo": "Run in-memory graph and tree algorithms without a database.",
            "neo4j": "Persist nodes and relationships and traverse paths in Neo4j.",
            "neo4j-dishka": "Manage a Neo4j connection through Dishka.",
            "neo4j-spatial": "Use Neo4j spatial properties with Shapely.",
        },
    ),
    *_extras(
        "security",
        "papilio-security",
        ">=0.1.0,<0.2",
        (
            "passwords",
            "passwords-bcrypt",
            "passwords-django",
            "passwords-werkzeug",
            "passwords-async",
            "passwords-dishka",
            "stripe",
            "slack",
            "ed",
            "fernet",
            "aead",
            "xchacha",
            "secretstream",
            "hpke",
            "ige",
            "jwe",
            "kms-aws",
            "kms-vault",
            "siv",
            "wrap",
            "jwt",
            "totp",
        ),
    ),
    *_extras(
        "tabular",
        "papilio-tabular",
        ">=0.1.0,<0.2",
        (
            "all",
            "delimited",
            "dishka",
            "excel",
            "jsonl",
        ),
    ),
    Capability("tabular", "csv", "papilio-tabular[delimited,dishka]>=0.1.0,<0.2", "Typed CSV."),
    Capability("tabular", "tsv", "papilio-tabular[delimited,dishka]>=0.1.0,<0.2", "Typed TSV."),
    *_extras(
        "locale",
        "papilio-locale",
        ">=0.1.0,<0.2",
        (
            "all",
            "ar",
            "calendar-chinese",
            "calendar-civil",
            "calendar-hijri",
            "calendar-japanese",
            "calendars",
            "dates",
            "de",
            "en",
            "es",
            "fa",
            "fr",
            "hi",
            "ja",
            "pt",
            "ru",
            "tr",
            "zh",
        ),
    ),
    *_extras(
        "tasks",
        "papilio-tasks",
        ">=4.2.0,<5",
        (
            "taskiq-dishka",
            "taskiq-rabbit-dishka",
            "taskiq-postgres-schedule",
            "taskiq-all",
            "faststream-results-redis",
            "faststream-cli",
            "faststream-dishka",
            "faststream-rabbit-dishka",
            "faststream-outbox-postgresql",
            "faststream-outbox-postgresql-dishka",
            "faststream-inbox-postgresql",
            "faststream-inbox-postgresql-dishka",
            "faststream-redis-dishka",
            "faststream-nats-dishka",
            "faststream-kafka-dishka",
            "faststream-confluent-dishka",
            "faststream-mqtt-dishka",
            "faststream-all",
            "celery-cli",
            "celery-gevent",
            "celery-redbeat",
            "celery-solar",
            "celery-results-sqlalchemy",
            "celery-results-s3",
            "celery-pydantic",
        ),
    ),
    Capability("cli", "rich", "papilio-cli>=0.2.0,<0.3", "Papilio terminal presentation."),
    *_extras("cli", "papilio-cli", ">=0.2.0,<0.3", ("click", "dishka")),
)


_WIRED = {
    ("search", "elasticsearch"): "elasticsearch",
    ("search", "typesense"): "typesense",
    ("vector", "qdrant"): "qdrant",
    ("vector", "chroma"): "chroma",
    ("graph", "neo4j-dishka"): "neo4j",
}
_DEFAULTS = {
    "ratelimit": "memory",
    "redis": "client",
    "cache": "app",
    "db": "sqlalchemy",
    "aiogram": "client",
    "aiohttp": "client",
    "httpx": "client",
    "grpc": "client",
}
_TASK_DEFAULTS = {
    "taskiq": "taskiq-memory",
    "faststream": "faststream-rabbit",
    "celery": "celery-memory",
    "taskiq-redis": "taskiq-redis-list",
    "faststream-redis": "faststream-redis-list",
}


def _task_entry(name: str) -> Capability:
    key = _TASK_DEFAULTS.get(name, name)
    broker = BROKERS[key]
    extras = ",".join(broker.extras)
    return Capability(
        "tasks",
        name,
        f"papilio-tasks[{extras}]>=4.2.0,<5",
        f"Wire {broker.engine} with {broker.transport}.",
        "recipe",
        key,
    )


def _wired(entry: Capability) -> Capability:
    if entry.group == "cache" and entry.name in {"memory", "redis", "layered"}:
        return replace(entry, mode="recipe")
    key = _WIRED.get((entry.group, entry.name))
    return replace(entry, mode="recipe", integration=key) if key else entry


CATALOG = tuple(map(_wired, _PACKAGES)) + tuple(
    _task_entry(key) for key in (*_TASK_DEFAULTS, *BROKERS)
)
_INTEGRATIONS = {entry.integration: entry for entry in CATALOG if entry.integration}
_INTEGRATIONS.update({engine: _task_entry(engine) for engine in ENGINES})


def capabilities(group: str | None = None) -> tuple[Capability, ...]:
    if group == "integration":
        return tuple(
            replace(entry, group="integration", name=key) for key, entry in _INTEGRATIONS.items()
        )
    entries = tuple(entry for entry in CATALOG if group is None or group == entry.group)
    if not entries:
        raise ValueError(f"Unknown capability group {group!r}. Run 'papilio list'.")
    return entries


def _options(group: str, names: list[str], broker: str | None) -> tuple[str, list[str]]:
    if group == "integration" and broker is not None:
        group = "tasks"
    if group == "tasks" and names == ["all"]:
        names = list(ENGINES)
    if group in _INTEGRATIONS and group not in _DEFAULTS:
        if group in ENGINES:
            group, names = "tasks", [group] if not names else [f"{group}-{name}" for name in names]
        elif not names:
            group, names = "integration", [group]
    if not names and group in _DEFAULTS:
        names = [_DEFAULTS[group]]
    if group == "integration" and names == ["all"]:
        names = [name for name in _INTEGRATIONS if "-" not in name]
    if not names:
        raise ValueError(f"Select an option from 'papilio list {group}'.")
    return group, names


def _broker_option(group: str, names: list[str], broker: str) -> str:
    if group != "tasks" or len(names) != 1 or names[0] not in ENGINES:
        raise ValueError("Select exactly one task engine when using --broker.")
    if broker == "redis" and names[0] == "celery":
        broker = "redis-list"
    return f"{names[0]}-{broker}"


def _select_worker(
    chosen: tuple[Capability, ...], instance: str | None, results: str | None
) -> tuple[Capability, ...]:
    if len(chosen) != 1 or chosen[0].group != "tasks":
        raise ValueError("Select one Taskiq or FastStream broker.")
    if results not in (None, "redis"):
        raise ValueError("Use --results redis with one Taskiq or FastStream broker.")
    entry = chosen[0]
    key = entry.integration
    if results is not None:
        key += "+redis"
    if instance is not None:
        key += f":{instance}"
    selected = broker_for(key)
    if selected is None:
        raise ValueError("Select one Taskiq or FastStream broker.")
    entry = replace(entry, integration=key)
    if results is not None:
        extras = ",".join(selected.extras)
        entry = replace(entry, requirement=f"papilio-tasks[{extras}]>=4.2.0,<5")
        return (_INTEGRATIONS["redis"], entry)
    return (entry,)


def select(
    group: str,
    names: list[str],
    broker: str | None = None,
    *,
    instance: str | None = None,
    results: str | None = None,
) -> tuple[Capability, ...]:
    group, names = _options(group, names, broker)
    if broker is not None:
        names = [_broker_option(group, names, broker)]
    entries = capabilities(group)
    by_name = {entry.name: entry for entry in entries}
    if names == ["all"] and group == "tools" and instance is None and results is None:
        return entries
    missing = [name for name in names if name not in by_name]
    if missing:
        detail = ", ".join(missing)
        raise ValueError(f"Unknown {group} option: {detail}. Run 'papilio list {group}'.")
    chosen = tuple(by_name[name] for name in dict.fromkeys(names))
    if instance is not None or results is not None:
        return _select_worker(chosen, instance, results)
    backends = {"memory", "redis", "layered"}.intersection(names)
    if group == "ratelimit" and "redis" in names:
        if len(backends) > 1:
            raise ValueError("Choose one rate limit backend.")
        return (by_name["memory"], _INTEGRATIONS["redis"], *chosen)
    if group == "cache" and backends:
        if len(backends) > 1:
            raise ValueError("Choose one cache backend.")
        shared = (_INTEGRATIONS["redis"],) if "redis" in names or "layered" in names else ()
        return (by_name["app"], *shared, *chosen)
    return chosen
