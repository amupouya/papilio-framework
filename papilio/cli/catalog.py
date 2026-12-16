from dataclasses import dataclass
from typing import Literal

Mode = Literal["bundled", "dependency", "recipe"]


@dataclass(frozen=True, slots=True)
class Capability:
    group: str
    name: str
    requirement: str
    description: str
    mode: Mode = "dependency"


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
CATALOG = (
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
    ),
    *_extras(
        "redis",
        "papilio-redis",
        ">=0.1.0,<0.2",
        {"models": "Add Pydantic support for store.JsonCodec and store.Json."},
    ),
    Capability("api", "fastapi", "papilio-api[fastapi-dishka]>=0.1.4,<0.2", "FastAPI with Dishka."),
    Capability(
        "api", "litestar", "papilio-api[litestar-dishka]>=0.1.4,<0.2", "Litestar with Dishka."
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
    Capability("db", "sqlalchemy", "papilio-db[sqlalchemy-dishka]>=6.0.2,<7", "SQLAlchemy."),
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
    ),
    *_extras(
        "cache",
        "papilio-cache",
        ">=0.1.0,<0.2",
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
        ">=4.1.2,<5",
        (
            "taskiq",
            "taskiq-zmq",
            "taskiq-rabbit",
            "taskiq-dishka",
            "taskiq-rabbit-dishka",
            "taskiq-redis",
            "taskiq-nats",
            "taskiq-kafka",
            "taskiq-sqs",
            "taskiq-aio-sqs",
            "taskiq-postgresql",
            "taskiq-postgres-schedule",
            "taskiq-ydb",
            "taskiq-service-bus",
            "taskiq-all",
            "faststream",
            "faststream-cli",
            "faststream-dishka",
            "faststream-rabbit",
            "faststream-rabbit-dishka",
            "faststream-outbox-postgresql",
            "faststream-outbox-postgresql-dishka",
            "faststream-inbox-postgresql",
            "faststream-inbox-postgresql-dishka",
            "faststream-redis",
            "faststream-redis-dishka",
            "faststream-nats",
            "faststream-nats-dishka",
            "faststream-kafka",
            "faststream-kafka-dishka",
            "faststream-confluent",
            "faststream-confluent-dishka",
            "faststream-mqtt",
            "faststream-mqtt-dishka",
            "faststream-all",
            "celery",
            "celery-rabbit",
            "celery-memory",
            "celery-redis-list",
            "celery-sqs",
            "celery-pgmq",
            "celery-confluent",
            "celery-gcpubsub",
            "celery-zookeeper",
            "celery-azure-storage-queues",
            "celery-cli",
            "celery-gevent",
            "celery-redbeat",
            "celery-solar",
            "celery-results-sqlalchemy",
            "celery-results-s3",
            "celery-pydantic",
            "all",
        ),
    ),
    Capability("cli", "rich", "papilio-cli>=0.1.0,<0.2", "Papilio terminal presentation."),
    *_extras("cli", "papilio-cli", ">=0.1.0,<0.2", ("click",)),
)


def capabilities(group: str | None = None) -> tuple[Capability, ...]:
    entries = tuple(entry for entry in CATALOG if group is None or group == entry.group)
    if not entries:
        raise ValueError(f"Unknown capability group {group!r}. Run 'papilio list'.")
    return entries


def select(group: str, names: list[str], broker: str | None = None) -> tuple[Capability, ...]:
    entries = capabilities(group)
    by_name = {entry.name: entry for entry in entries}
    if not names and group == "redis":
        names = ["client"]
    if not names and group == "cache":
        names = ["app"]
    if not names:
        raise ValueError(f"Select an option from 'papilio list {group}'.")
    if broker is not None:
        if group != "tasks" or len(names) != 1:
            raise ValueError("Select exactly one task engine when using --broker.")
        names = [f"{names[0]}-{broker}"]
    if names == ["all"] and group == "tools":
        return entries
    missing = [name for name in names if name not in by_name]
    if missing:
        detail = ", ".join(missing)
        raise ValueError(f"Unknown {group} option: {detail}. Run 'papilio list {group}'.")
    return tuple(by_name[name] for name in dict.fromkeys(names))
