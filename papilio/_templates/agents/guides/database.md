# Papilio DB sessions, transactions and external I/O

Read the configured ORM first. The examples below use SQLAlchemy through
Papilio DB. Use the matching context, transaction API and lifespan for
Tortoise or Oxyde.

| Work | Session boundary |
| --- | --- |
| A short request that only reads or writes the database | Use one request-scoped session and pass it to the repositories. |
| Several writes that must commit together | Bind a session and open one explicit `transactions.atomic()` before database work. |
| DB read, then remote HTTP or other slow I/O, then DB write | Read a typed snapshot in a short session, release it, await the external work, and open a fresh session for the write. |
| Concurrent database work | Give each independently executing task its own session. Bound concurrency and keep commit ownership explicit. |

## Separate DB operations from external work

Use an **application-scoped** `SessionHandler` for discrete database phases.
Dishka's `EngineProvider` supplies the application-scoped engine and a
request-scoped session. Papilio DB's `@session` opens a child request per
call when the handler is resolved in application scope. A handler resolved
in request scope reuses that request and its session. Decorating two
methods on a request-scoped handler leaves the session owned by the outer
request. Avoid starting a request-scoped DB query before a long external
await in that flow.

This example assumes the feature defines `Orders`, `OrderSnapshot` and
`Quote`. The snapshot contains plain typed data, including any revision
used for concurrency checks.

```python
from dishka import Provider, Scope
from papilio_db.sqlalchemy import AsyncSession, transactions
from papilio_db.sqlalchemy.dishka import FromDishka, SessionHandler, session


class OrderDatabase(SessionHandler):
    @session
    async def snapshot(
        self,
        order_id: int,
        db: FromDishka[AsyncSession],
    ) -> OrderSnapshot:
        orders = Orders(db)
        snapshot = await orders.snapshot(order_id)
        return snapshot

    @session
    async def save_quote(
        self,
        snapshot: OrderSnapshot,
        quote: Quote,
        db: FromDishka[AsyncSession],
    ) -> None:
        async with transactions.atomic():
            orders = Orders(db)
            await orders.save_quote_if_current(snapshot.id, snapshot.revision, quote)


provider = Provider()
provider.provide(OrderDatabase, scope=Scope.APP)


async def refresh_quote(order_id: int, db: OrderDatabase, gateway: QuoteGateway) -> None:
    snapshot = await db.snapshot(order_id)
    quote = await gateway.fetch(snapshot.lookup_key)
    await db.save_quote(snapshot, quote)
```

The version check belongs to the write transaction because other requests
can change the order during the HTTP call. Give external side effects their
own idempotency policy. Use the appropriate native Outbox when an event must
survive with a committed DB write.

When explicit scopes are clearer, inject the app-scoped `Engine` and use
`async with engine.session() as db` around each DB phase. Use
`with transactions.use_session(db)` for manually opened sessions when
calling `transactions.atomic()`. Consume streaming results and copy any
data the next phase needs before releasing its session. Returning an ORM
object to be lazy-loaded later can accidentally reopen work or fail after
the session closes.

## Repository, transaction and migration decisions

- Use the repository or query helper that fits the operation and selected
  dialect. The caller owns its session and commit. Roll related writes into
  a single transaction when the business operation promises atomicity.
- `atomic()` joins an already active explicit transaction. Use
  `begin_nested()` for a savepoint. Catch recoverable errors after the
  savepoint exits so rollback finishes first. SQLAlchemy may implicitly
  begin a transaction on reads, so a deliberate write transaction should
  start before those operations on the same session.
- Use the selected ORM's migration tooling. With the SQLAlchemy Alembic
  extra, use `papilio-alembic` and model discovery when configured. Verify
  migration output, upgrades and reversals against an isolated database
  matching the dialect being changed.

[Papilio DB SQLAlchemy guide](https://github.com/amupouya/papilio-db/blob/main/docs/sqlalchemy.md)
· [Data access standards](../standards/python-web/guides/data.md)

[SQLAlchemy async sessions and concurrency](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html#using-asyncsession-with-concurrent-tasks)
