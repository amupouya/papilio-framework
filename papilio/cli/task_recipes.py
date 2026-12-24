"""Generate native Papilio Tasks apps and explicit worker entrypoints."""

import json
import re
from dataclasses import dataclass, replace
from importlib.resources import files
from pathlib import Path
from string import Template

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
    name: str = ""
    results: bool = False

    @property
    def instance(self) -> str:
        return f"{self.engine}_{self.name}" if self.name else self.engine

    @property
    def router(self) -> str:
        return f"{self.name}_router" if self.name else "router"

    @property
    def key(self) -> str:
        return f"{self.engine}-{self.transport}"

    @property
    def config(self) -> str:
        return f"{ENGINES[self.engine]}Config"

    @property
    def module(self) -> str:
        default = self.transport.replace("-", "_")
        name = {"aio-sqs": "sqs", "nats-jetstream": "nats"}.get(self.transport, default)
        return f"papilio_tasks.{self.engine}.brokers.{name}"

    @property
    def extras(self) -> tuple[str, ...]:
        extras = self.transport_extras
        if self.results:
            storage = "taskiq-redis" if self.engine == "taskiq" else "faststream-results-redis"
            if storage not in extras:
                return (*extras, storage)
        return extras

    @property
    def transport_extras(self) -> tuple[str, ...]:
        if self.key == "taskiq-memory":
            return ("taskiq",)
        if self.key == "taskiq-rabbit":
            return ("taskiq-rabbit-dishka",)
        if self.engine == "celery":
            return (self.key, "celery-cli") if self.worker else (self.key,)
        key = f"{self.engine}-redis" if self.transport.startswith("redis-") else self.key
        if self.transport == "nats-jetstream":
            key = "taskiq-nats"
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
            queue = self.instance if self.name else "jobs"
            values["queue"] = queue
            if self.transport == "nats-jetstream":
                values["stream_name"] = queue
                values["stream_config"] = {"retention": "workqueue"}
                values["consumer_config"] = {}
            if self.transport == "rabbit":
                values["exchange"] = "jobs"
            if self.transport == "postgresql":
                values["table"] = "papilio_jobs"
            if self.transport == "ydb":
                values["database"] = "/local"
            if self.transport in {"sqs", "aio-sqs"}:
                values["region"] = "us-east-1"
        if self.engine in {"taskiq", "faststream"}:
            values["broker_options"] = {}
        return values


BROKERS = {
    broker.key: broker
    for broker in (
        Broker("taskiq", "memory", "InMemory"),
        Broker("taskiq", "rabbit", "Rabbit", RABBIT),
        Broker("taskiq", "kafka", "Kafka", KAFKA),
        Broker("taskiq", "nats", "Nats", NATS),
        Broker("taskiq", "nats-jetstream", "Nats", NATS),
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


def broker_for(key: str) -> Broker | None:
    base, separator, name = key.partition(":")
    key = base.removesuffix("+redis")
    broker = BROKERS.get(key)
    if base.endswith("+redis"):
        if broker is None or broker.engine not in {"taskiq", "faststream"}:
            raise ValueError("Use --results redis with Taskiq or FastStream.")
        broker = replace(broker, results=True)
    if not separator:
        return broker
    if broker is None or broker.engine not in {"taskiq", "faststream"}:
        raise ValueError("Use --name with a Taskiq or FastStream broker.")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name == "beat":
        raise ValueError("Use a lowercase broker name such as reports. 'beat' is reserved.")
    return replace(broker, name=name)


def integration_name(key: str) -> str:
    broker = broker_for(key)
    return broker.instance if broker else key


def _template(name: str) -> Template:
    path = files("papilio").joinpath("_templates", "integrations", "tasks", f"{name}.py.tmpl")
    content = path.read_text(encoding="utf-8").rstrip()
    return Template(content)


def _construct(broker: Broker) -> str:
    if broker.key == "celery-memory":
        return "    app = transport.InMemoryApp()\n    app.conf.task_always_eager = True"
    if broker.engine == "celery":
        return _template("celery-broker").substitute(prefix=broker.prefix)
    create, attach = "return ", ""
    if broker.results and broker.engine == "taskiq":
        create = "instance = "
        attach = (
            "\n        if redis is not None:\n"
            "            backend = result_backend(options.results, redis)\n"
            "            instance.with_result_backend(backend)\n"
            "        return instance"
        )
    if broker.key == "taskiq-memory":
        if broker.results:
            return (
                "    def factory() -> transport.InMemoryBroker:\n"
                f"        instance = transport.InMemoryBroker(**options.broker_options){attach}\n\n"
                "    app = transport.InMemoryApp(broker_factory=factory)"
            )
        return (
            "    factory = partial(transport.InMemoryBroker, **options.broker_options)\n"
            "    app = transport.InMemoryApp(broker_factory=factory)"
        )
    if broker.engine == "faststream":
        return "    app = create_transport(options)"
    if broker.transport.startswith("redis-"):
        native = {
            "redis-list": "ListQueueBroker",
            "redis-pubsub": "PubSubBroker",
            "redis-stream": "RedisStreamBroker",
        }[broker.transport]
        defaults = ""
        if broker.transport == "redis-stream":
            defaults = '        kwargs.setdefault("consumer_id", "0")\n'
        return _template("taskiq-redis").substitute(
            prefix=broker.prefix, native=native, defaults=defaults, create=create, attach=attach
        )
    return _template(broker.key).substitute(create=create, attach=attach)


def _config_fields(broker: Broker, imports: list[str]) -> list[str]:
    if broker.engine == "celery" and broker.worker:
        imports.append("from pydantic import BaseModel, NonNegativeInt, PositiveFloat, SecretStr")
        return [
            "    url: SecretStr",
            "    broker_pool_limit: NonNegativeInt = 10",
            "    broker_pool_acquire_timeout: PositiveFloat | None = None",
        ]
    secret = ", SecretStr" if broker.url is not None else ""
    field = ", Field" if broker.engine != "celery" else ""
    imports.append(f"from pydantic import BaseModel{field}{secret}")
    fields: list[str] = []
    for key, value in broker.defaults.items():
        if key == "url":
            fields.append("    url: SecretStr")
        elif isinstance(value, dict):
            default = f"default={json.dumps(value)}" if value else "default_factory=dict"
            fields.append(f"    {key}: dict[str, Any] = Field({default}, repr=False)")
        else:
            fields.append(f'    {key}: str = "{value}"')
    return fields


def _faststream_factory(broker: Broker, imports: list[str]) -> str:
    module = "redis" if broker.transport.startswith("redis-") else broker.transport
    native = "RedisBroker" if module == "redis" else f"{broker.prefix}Broker"
    symbols = "Channel, RabbitBroker" if module == "rabbit" else native
    imports.append(f"from faststream.{module} import {symbols}")
    # Preserve the delivery settings of the Papilio Tasks factories.
    defaults = {
        "KafkaBroker": '    kwargs.setdefault("acks", "all")\n',
        "RabbitBroker": (
            "    channel = Channel(publisher_confirms=True, on_return_raises=True)\n"
            '    kwargs.setdefault("default_channel", channel)\n'
        ),
    }
    settings = defaults.get(native, "")
    source = _template("faststream").substitute(
        prefix=broker.prefix, native=native, defaults=settings
    )
    return source + "\n\n\n"


def _async_imports(broker: Broker) -> str:
    stdlib = "from collections.abc import AsyncGenerator\n"
    if broker.results and broker.engine == "faststream":
        stdlib += "from datetime import timedelta\n"
    if broker.transport == "memory" or broker.engine == "faststream" or broker.results:
        stdlib += "from functools import partial\n"
    types = "Any, Literal" if broker.results else "Any"
    if broker.results and broker.engine == "faststream" and broker.name:
        types = "Annotated, Any, Literal"
    stdlib += f"from typing import {types}\n"
    return stdlib


def adapter(broker: Broker, section: str) -> str:
    construct = _construct(broker)
    factory = ""
    result_config = ""
    readers = ""
    local_imports = ""
    provider_args = ""
    task_results = broker.results and broker.engine == "taskiq"
    generic = {
        "taskiq-nats": "[transport.NatsBroker]",
        "taskiq-nats-jetstream": "[transport.PullBasedJetStreamBroker]",
    }.get(broker.key, "")
    imports = [f"import {broker.module} as transport", "from dishka import Provider, Scope"]
    if broker.engine == "celery":
        stdlib = "from collections.abc import Generator\n"
        provider = _template("celery").substitute(prefix=broker.prefix)
    else:
        stdlib = _async_imports(broker)
        runner = broker.transport == "memory"
        # FastStream sends events without registering the worker's subscriptions.
        source = "app = build(options, roots)"
        if broker.engine == "faststream":
            source = construct.strip()
            factory = _faststream_factory(broker, imports)
        if broker.results:
            result_config = (
                _template("result-config").substitute(instance=broker.instance) + "\n\n\n"
            )
            if task_results:
                imports.extend(
                    [
                        "from papilio_tasks.taskiq.results.reader import "
                        "ResultReader, open_results",
                        "from papilio_tasks.taskiq.results.redis import RedisAsyncResultBackend",
                        "from taskiq.serializers import JSONSerializer",
                    ]
                )
                local_imports = "\nfrom .redis import RedisConfig"
                source = "app = build(options, roots, redis)"
                provider_args = ", redis: RedisConfig | None"
                factory = _template("taskiq-results").substitute() + "\n\n\n"
                readers = _template("taskiq-reader").substitute(instance=broker.instance)
            else:
                imports.extend(
                    [
                        "from papilio_redis import Client",
                        "from papilio_tasks.faststream.results import ResultReader",
                        "from papilio_tasks.faststream.results.redis import RedisResultBackend",
                    ]
                )
                client = "Client[bytes]"
                if broker.name:
                    imports.append("from dishka import FromComponent")
                    client = 'Annotated[Client[bytes], FromComponent("")]'
                readers = _template("faststream-results").substitute(client=client)
            readers = "\n" + readers + "\n"
        provider = _template("producer").substitute(
            readers=readers,
            source=source,
            component=f', component="{broker.instance}"' if broker.name else "",
            producer="InMemoryRunner" if runner else f"{broker.prefix}Producer",
            method="run" if runner else "producer",
        )
        if broker.transport in {"sqs", "aio-sqs"}:
            kind = "capo" if broker.transport == "sqs" else "aio"
            imports.append(f"from {broker.module}.{kind} import SQSBroker, SQSQueue")
    imports.append("from papilio_tools.discovery import get, load_modules")
    fields = _config_fields(broker, imports)
    if broker.results:
        fields.append("    results: ResultConfig = Field(default_factory=ResultConfig)")
    arguments = f"options: {broker.config}, roots: tuple[str, ...]"
    if task_results:
        arguments += ", redis: RedisConfig | None = None"
    if task_results or broker.key == "taskiq-nats-jetstream":
        arguments = f"\n    {arguments}\n"
    headers = "\n".join(imports)
    return (
        _template("app")
        .substitute(
            stdlib=stdlib,
            imports=headers,
            prefix=broker.prefix,
            config=broker.config,
            fields="\n".join(fields) or "    pass",
            factory=factory,
            generic=generic,
            arguments=arguments,
            local_imports=local_imports,
            result_config=result_config,
            provider_args=provider_args,
            construct=construct,
            section=section,
            router=broker.router,
            provider=provider,
        )
        .lstrip()
        + "\n"
    )


def has_legacy_worker(base: Path, engine: str) -> bool:
    """Keep existing projects on their original Procfile targets."""
    worker = base / "cli" / f"{engine}_worker.py"
    target = base / "platform" / f"{engine}.py"
    return worker.is_file() and not target.exists()


def process_source(broker: Broker) -> str:
    template = _template(f"{broker.engine}-app")
    if broker.engine == "faststream":
        imports = "from faststream import FastStream"
        setup = "    app.use_dishka(*bindings)"
        if broker.results:
            imports = (
                "from dishka import make_async_container\n"
                "from faststream import FastStream\n"
                "from papilio_tasks.faststream.dependencies.dishka import setup_dishka\n"
                "from papilio_tasks.faststream.results import ResultMiddleware\n"
                "from papilio_tasks.faststream.results.redis import RedisResultBackend"
            )
            component = f', component="{broker.instance}"' if broker.name else ""
            setup = _template("faststream-result-setup").substitute(component=component) + "\n"
        return template.substitute(instance=broker.instance, imports=imports, setup=setup) + "\n"
    return (
        template.substitute(
            instance=broker.instance,
            redis=", settings.redis" if broker.results else "",
            required=" or settings.redis is None" if broker.results else "",
            enabled=" and redis" if broker.results else "",
        )
        + "\n"
    )


def processes(package: str, broker: Broker) -> dict[str, str]:
    engine = broker.engine
    target = f"{package}.platform.{broker.instance}"
    process = f"{engine}-{broker.name}" if broker.name else engine
    if engine == "taskiq":
        return {
            process: f"papilio-tasks broker run {target}:create_broker",
            f"{process}-beat": f"papilio-tasks scheduler beat {target}:create_scheduler",
        }
    if engine == "celery":
        return {
            engine: f"papilio-celery worker run {target}:app",
            "celery-beat": f"papilio-celery scheduler beat {target}:app",
        }
    return {process: f"papilio-faststream worker run {target}:create_app --factory"}


def test_source(package: str, broker: Broker) -> str:
    if broker.key == "taskiq-memory":
        return _template("test-memory").substitute(package=package, instance=broker.instance) + "\n"
    if broker.key == "celery-memory":
        return _template("test-celery").substitute(package=package) + "\n"
    if broker.engine == "celery":
        return _template("test-celery-broker").substitute(package=package, url=broker.url) + "\n"
    if broker.key in {"taskiq-nats", "taskiq-nats-jetstream"}:
        return (
            _template(f"test-{broker.key}").substitute(
                package=package, url=broker.url, instance=broker.instance
            )
            + "\n"
        )
    arguments = "" if broker.url is None else f'url=SecretStr("{broker.url}")'
    source = _template("test").substitute(
        package=package,
        engine=broker.instance,
        config=broker.config,
        arguments=arguments,
    )
    if arguments:
        source = "from pydantic import SecretStr\n\n" + source
    return source.rstrip() + "\n"


def runtime_source() -> str:
    return _template("celery-runtime").substitute() + "\n"
