"""Generate native Papilio Tasks apps and explicit worker entrypoints."""

from dataclasses import dataclass
from importlib.resources import files
from string import Template

from .layouts import Layout

ENGINES = {"taskiq": "Taskiq", "faststream": "FastStream", "celery": "Celery"}
REDIS = "redis://127.0.0.1:6379/0"
RABBIT = "amqp://guest:guest@127.0.0.1:5672/"
KAFKA = "127.0.0.1:9092"
NATS = "nats://127.0.0.1:4222"


@dataclass(frozen=True)
class Broker:
    engine: str
    transport: str
    prefix: str
    url: str | None = None

    @property
    def key(self) -> str:
        return f"{self.engine}-{self.transport}"

    @property
    def config(self) -> str:
        return f"{ENGINES[self.engine]}Config"

    @property
    def module(self) -> str:
        name = "sqs" if self.transport == "aio-sqs" else self.transport.replace("-", "_")
        return f"papilio_tasks.{self.engine}.brokers.{name}"

    @property
    def extras(self) -> tuple[str, ...]:
        if self.key == "taskiq-memory":
            return ("taskiq",)
        if self.key == "taskiq-rabbit":
            return ("taskiq-rabbit-dishka",)
        if self.engine == "celery":
            return (self.key, "celery-cli") if self.worker else (self.key,)
        key = f"{self.engine}-redis" if self.transport.startswith("redis-") else self.key
        if self.engine == "faststream":
            return (f"{key}-dishka", "faststream-cli", "faststream-dishka")
        return (key, "taskiq-dishka")

    @property
    def worker(self) -> bool:
        return self.transport != "memory"

    @property
    def defaults(self) -> dict[str, object]:
        values: dict[str, object] = {} if self.url is None else {"url": self.url}
        if self.engine == "celery" and self.worker:
            values.update(broker_pool_limit=10, broker_pool_acquire_timeout=None)
        if self.engine == "taskiq" and self.transport not in {"memory", "zmq"}:
            values["queue"] = "jobs"
            if self.transport == "rabbit":
                values["exchange"] = "jobs"
            if self.transport == "postgresql":
                values["table"] = "papilio_jobs"
            if self.transport == "ydb":
                values["database"] = "/local"
            if self.transport in {"sqs", "aio-sqs"}:
                values["region"] = "us-east-1"
        return values


BROKERS = {
    broker.key: broker
    for broker in (
        Broker("taskiq", "memory", "InMemory"),
        Broker("taskiq", "rabbit", "Rabbit", RABBIT),
        Broker("taskiq", "kafka", "Kafka", KAFKA),
        Broker("taskiq", "nats", "Nats", NATS),
        Broker("taskiq", "zmq", "ZeroMQ", "tcp://127.0.0.1:5555"),
        Broker("taskiq", "postgresql", "PostgreSQL", "postgresql://localhost/jobs"),
        Broker("taskiq", "service-bus", "ServiceBus", ""),
        Broker("taskiq", "sqs", "SQS"),
        Broker("taskiq", "aio-sqs", "SQS"),
        Broker("taskiq", "ydb", "Ydb", "grpc://localhost:2136"),
        Broker("faststream", "rabbit", "Rabbit", RABBIT),
        Broker("faststream", "kafka", "Kafka", KAFKA),
        Broker("faststream", "confluent", "Kafka", KAFKA),
        Broker("faststream", "nats", "Nats", NATS),
        Broker("faststream", "mqtt", "MQTT", "mqtt://localhost:1883"),
        Broker("taskiq", "redis-list", "RedisList", REDIS),
        Broker("taskiq", "redis-pubsub", "RedisPubSub", REDIS),
        Broker("taskiq", "redis-stream", "RedisStream", REDIS),
        Broker("faststream", "redis-list", "RedisList", REDIS),
        Broker("faststream", "redis-pubsub", "RedisPubSub", REDIS),
        Broker("faststream", "redis-stream", "RedisStream", REDIS),
        Broker("celery", "memory", "InMemory"),
        Broker("celery", "rabbit", "Rabbit", RABBIT),
        Broker("celery", "redis-list", "RedisList", REDIS),
        Broker("celery", "sqs", "SQS", "sqs://"),
        Broker("celery", "pgmq", "PGMQ", "pgmq://localhost/jobs"),
        Broker("celery", "confluent", "Confluent", "confluentkafka://localhost:9092"),
        Broker("celery", "gcpubsub", "PubSub", "gcpubsub://projects/example"),
        Broker("celery", "zookeeper", "ZooKeeper", "zookeeper://localhost:2181"),
        Broker("celery", "azure-storage-queues", "AzureStorageQueues", ""),
    )
}


def _template(name: str) -> Template:
    path = files("papilio").joinpath("_templates", "integrations", "tasks", f"{name}.py.tmpl")
    content = path.read_text(encoding="utf-8").rstrip()
    return Template(content)


def _construct(broker: Broker) -> str:
    if broker.key == "celery-memory":
        return "    app = transport.InMemoryApp()\n    app.conf.task_always_eager = True"
    if broker.engine == "celery":
        return _template("celery-broker").substitute(prefix=broker.prefix)
    if broker.key == "taskiq-memory":
        return "    app = transport.InMemoryApp()"
    args = "options.url.get_secret_value()"
    if broker.engine == "taskiq":
        if not broker.transport.startswith("redis-"):
            return _template(broker.key).substitute()
        args += ", queue=options.queue"
    return f"    app = transport.{broker.prefix}App({args})"


def adapter(broker: Broker, layout: str) -> str:
    native = broker.engine == "faststream" or broker.key == "taskiq-rabbit"
    stdlib = ""
    imports = [f"import {broker.module} as transport"]
    if native:
        imports.append("from dishka import Provider")
        imports.append(f"from {broker.module}.dishka import {broker.prefix}ProducerProvider")
        provider = f"    return {broker.prefix}ProducerProvider(build(options, roots))"
    else:
        imports.append("from dishka import Provider, Scope")
        if broker.engine == "celery":
            stdlib = "from collections.abc import Iterator\n"
            provider = _template("celery").substitute(prefix=broker.prefix)
        else:
            stdlib = "from collections.abc import AsyncIterator\n"
            runner = broker.transport == "memory"
            provider = _template("producer").substitute(
                producer="InMemoryRunner" if runner else f"{broker.prefix}Producer",
                method="run" if runner else "producer",
            )
            if broker.transport in {"sqs", "aio-sqs"}:
                kind = "capo" if broker.transport == "sqs" else "aio"
                imports.append(f"from {broker.module}.{kind} import SQSBroker, SQSQueue")
    imports.append("from papilio_tools.discovery import get, load_modules")
    if broker.engine == "celery" and broker.worker:
        imports.append("from pydantic import BaseModel, NonNegativeInt, PositiveFloat, SecretStr")
        fields = [
            "    url: SecretStr",
            "    broker_pool_limit: NonNegativeInt = 10",
            "    broker_pool_acquire_timeout: PositiveFloat | None = None",
        ]
    else:
        secret = ", SecretStr" if broker.url is not None else ""
        imports.append(f"from pydantic import BaseModel{secret}")
        fields = [
            "    url: SecretStr" if key == "url" else f'    {key}: str = "{value}"'
            for key, value in broker.defaults.items()
        ]
    section = "stream" if broker.engine == "faststream" else broker.engine
    modules = f'sections["{section}"]'
    if layout == "modular":
        section = "tasks"
        modules = 'sections["tasks"]'
    headers = "\n".join(imports)
    construct = _construct(broker)
    return (
        _template("app")
        .substitute(
            stdlib=stdlib,
            imports=headers,
            prefix=broker.prefix,
            config=broker.config,
            fields="\n".join(fields) or "    pass",
            construct=construct,
            section=section,
            modules=modules,
            provider=provider,
        )
        .lstrip()
        + "\n"
    )


def entrypoints(broker: Broker) -> dict[str, str]:
    if not broker.worker:
        return {}
    roles = ["worker", "scheduler"] if broker.engine == "taskiq" else ["worker"]
    return {
        f"{broker.engine}_{role}.py": _template(f"{broker.engine}-{role}").substitute() + "\n"
        for role in roles
    }


def processes(package: str, broker: Broker) -> dict[str, str]:
    engine = broker.engine
    target = f"{package}.cli.{engine}_worker"
    if engine == "taskiq":
        commands = {
            engine: f"papilio-tasks broker run {target}:broker",
            "taskiq-beat": f"papilio-tasks scheduler beat {package}.cli.taskiq_scheduler:scheduler",
        }
    elif engine == "celery":
        commands = {
            engine: f"papilio-celery worker run {target}:app",
            "celery-beat": f"papilio-celery scheduler beat {target}:app",
        }
    else:
        commands = {engine: f"papilio-faststream worker run {target}:app"}
    return commands


def _health_module(layout: str, template: str) -> str:
    paths = Layout(layout).feature_paths("health")
    path = paths.get(template, paths["domain/data.py"])
    return path.removesuffix(".py").replace("/", ".")


def test_source(package: str, broker: Broker, feature: str, layout: str) -> str:
    if broker.key == "celery-memory":
        module = _health_module(layout, "providers.py")
        providers = f"{package}.apps.{module}"
        test = _template("test-celery").substitute(
            feature=feature, package=package, providers=providers
        )
        return test + "\n"
    if broker.engine == "celery":
        test = _template("test-celery-broker").substitute(
            package=package, url=broker.url, feature=feature
        )
        return test + "\n"
    if broker.key == "taskiq-memory":
        return _template("test-memory").substitute(feature=feature, package=package) + "\n"
    arguments = "" if broker.url is None else f'url=SecretStr("{broker.url}")'
    source = _template("test").substitute(
        package=package,
        engine=broker.engine,
        config=broker.config,
        arguments=arguments,
    )
    if arguments:
        source = "from pydantic import SecretStr\n\n" + source
    return source.rstrip() + "\n"


def runtime_source() -> str:
    return _template("celery-runtime").substitute() + "\n"


def handler(broker: Broker, package: str, layout: str) -> str:
    if broker.engine == "celery":
        contract = _health_module(layout, "contracts/services.py")
        source = _template("celery-handler").substitute(
            module=broker.module, prefix=broker.prefix, package=package, contract=contract
        )
        return source + "\n"
    options = {
        "rabbit": 'queue="health.probe"',
        "kafka": 'group_id="health"',
        "confluent": 'group_id="health"',
    }
    destinations = {
        "rabbit": 'exchange="health", routing_key="probe"',
        "kafka": 'topic="health.probe"',
        "confluent": 'topic="health.probe"',
        "mqtt": 'topic="health/probe"',
        "nats": 'subject="health.probe"',
        "redis-list": 'list="health.probe"',
        "redis-stream": 'stream="health.probe"',
        "redis-pubsub": 'channel="health.probe"',
    }
    destination = destinations.get(broker.transport, "")
    arguments = options.get(broker.transport, "")
    return (
        _template(f"{broker.engine}-handler").substitute(
            module=broker.module,
            prefix=broker.prefix,
            destination=destination,
            options=arguments,
        )
        + "\n"
    )
