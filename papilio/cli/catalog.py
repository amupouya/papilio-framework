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
    group: str, package: str, version: str, options: tuple[str, ...]
) -> tuple[Capability, ...]:
    return tuple(
        Capability(group, extra, f"{package}[{extra}]{version}", f"{package} extra")
        for extra in options
    )


_TOOLS = "papilio-tools>=0.4.0,<0.5"
CATALOG = (
    Capability("tools", "discovery", _TOOLS, "Discover declarations during startup.", "bundled"),
    Capability("tools", "thread", _TOOLS, "Run synchronous work in threads.", "bundled"),
    Capability("tools", "mapper", _TOOLS, "Map data to typed objects.", "bundled"),
    Capability("tools", "seq", _TOOLS, "Use sequence helpers.", "bundled"),
    Capability("tools", "validators", _TOOLS, "Check values and validate batches.", "bundled"),
    Capability(
        "tools",
        "settings",
        "papilio-tools[settings-dishka,settings-yaml]>=0.4.0,<0.5",
        "Typed settings, YAML and Dishka.",
    ),
    *_extras("tools", "papilio-tools", ">=0.4.0,<0.5", ("process", "numeric", "wings")),
    Capability(
        "redis",
        "client",
        "papilio-redis[dishka]>=0.1.0,<0.2",
        "Redis or Valkey settings and an app-scoped client.",
        "recipe",
    ),
    *_extras("redis", "papilio-redis", ">=0.1.0,<0.2", ("models",)),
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
        "papilio-cache[dishka,layered]>=0.1.1,<0.2",
        "Configure the application cache and its decorators.",
        "recipe",
    ),
    *_extras(
        "cache",
        "papilio-cache",
        ">=0.1.0,<0.2",
        (
            "memory",
            "redis",
            "redis-json",
            "layered",
            "dishka",
        ),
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
    *_extras("vector", "papilio-vector", ">=0.1.0,<0.2", ("chroma", "qdrant", "dishka")),
    *_extras(
        "graph", "papilio-graph", ">=0.1.1,<0.2", ("algo", "neo4j", "neo4j-dishka", "neo4j-spatial")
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
