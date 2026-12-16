# Data decisions and query contracts

For caching, Redis, graph traversal or vector retrieval, jump to the
matching package under “Choose the storage operation”. For relational
data, start with the model and the installed repository contract.

## Model the operation

Before declaring `File`, `Provider`, `ProviderCfg` or `Settings`, trace the
expected reads and writes. Identify who owns each record, relationship
cardinality, uniqueness scope, nullable values and what deletion means for
dependents. Names alone establish none of these. Enforce confirmed invariants
with suitable keys, unique constraints, nullability and referential actions.

If the tenant scope of settings is unknown, pause that decision. Ask whether
settings are global or per tenant. Recommend per-tenant ownership when tenants
can change values independently and explain that it requires tenant-scoped
keys, authorization and cache entries. Global settings share one value.
Continue work independent of that choice.

## Use the resolved stack

Inspect the project's resolved versions, public exports, nearest implemented
read and session provider. Check these candidates when the corresponding
integration is present.

- `papilio_db.sqlalchemy.orm` exposes model and mapping facilities such as
  `Model`, `Mapped`, `col` and `rel`.
- In `papilio_db.sqlalchemy.repos`, consider `IdRepo` for mapped identifiers,
  `Repo` for model operations and `QueryRepo` for custom reads using a
  caller-owned session. Inspect the base class before calling a method.
  For example, `QueryRepo` in papilio-db 6.0.2 supplies `self.db` for your
  own queries. Keep queries within the owner's data boundary.
- Check the project's existing session provider and transaction owner.
  Where selected, inspect `papilio_db.sqlalchemy.dishka` and
  `papilio_db.sqlalchemy.transactions`. Use native SQLAlchemy for an explicit
  project choice or a specific gap. Explain the gap and keep the lifecycle.
- For FastAPI, check `PageQry` and `page_result` in
  `papilio_api.fastapi.pagination`. Validate and render HTTP values in the
  adapter. Keep request objects, URLs and response envelopes out of services.

Verify the actual signatures and enabled extras locally before use.

## File search

The service accepts filters, one-based `page` and bounded `per_page`. Pass
these and the authorized scope to one logical repository operation. Derive
`offset = (page - 1) * per_page` once at the data boundary.

- **Exact total.** Two sequential statements in that method are fine. Count
  logical files before paging and fetch at most `per_page` files from the same
  authorized base and applicable filters. Prevent joins from multiplying hits
  or inflating counts, for example by filtering with existence predicates or
  paging unique file keys first. Apply the requested order with a unique
  tie-breaker before limiting. A page beyond the end returns no items and the
  correct total. Use a consistent snapshot only if the contract requires it.
  Never execute statements concurrently on one session.
- **Next page only.** When only `has_next` is promised, fetch at most
  `per_page + 1` unique hits, derive the flag and trim the extra row. Skip
  the count. Use a response shape that accepts the flag. A total-based
  helper such as `page_result` requires a real total.
- **Optional bounds.** Compute slider bounds only on request, with full
  authorization and the agreed filter scope. Keep independent options separate
  from hit filters and paging. Leave unrelated reads outside this operation.

## Writes and cached reads

The operation promising atomicity owns the transaction. Preserve the caller's
commit and rollback boundary. Bulk-load needed references and cache misses,
preserve requested ordering and check for N+1 reads as the page grows.
When a hit promises no SQL, consult the cache before acquiring a
session. Include every visibility dimension in the key. Populate from a
successful authoritative read and invalidate affected keys only after the
outer commit. A rollback leaves valid entries intact.

## Choose the storage operation

Start with the existing data owner and access pattern. A relational lookup,
a cached result, a Redis counter, a path through relationships and a vector
similarity query have different contracts. Use the smallest matching
operation. Check the installed backend and selected extras before adding
a service. Graphify inspects source code and has no role in application data.

### Cache repeated reads with papilio-cache

- For reusable derived results, inspect `from papilio_cache import cache`.
  Use `@cache.cached` for one read and `cache.cache_many` for a batch loader.
  Reuse the starter's binding. Explicit stores provide `get_many` for ordered
  keys, including duplicates and misses. Distinguish `MISSING` from cached
  false, zero or null values.
- For one process use `papilio_cache.memory` (`MemoryCache`,
  `AsyncMemoryCache`, `memoize` or `memoize_async`). For shared entries check
  `papilio_cache.redis.RedisCache` with the existing Redis client. Reserve the
  object codec for trusted writers. Check the `redis-json` extra for `JsonCodec`.
- Use `papilio_cache.layered.open_layered_cache` when repeated local hits
  justify a bounded local tier. Check freshness requirements, local TTL,
  subscription lifecycle and pool capacity. A subscriber needs a connection.
- Keep authorization outside the cached operation. Include tenant, visibility
  and relevant arguments in keys, especially when they come from `self`.
  Use consistent explicit keys across reads, bulk loads and `cache.delete`.
  Verify cache hits, misses, rollback and post-commit invalidation.

### Use papilio-redis for native state and coordination

Reuse an application-scoped `papilio_redis.Client` for Redis or Valkey.
Check byte versus text responses and server support. Bind stores once.
Use `ClusterClient` only for a cluster and check key slots for atomic work.
The application closes owned clients and leaves borrowed clients open.

| Need | Inspect first |
| --- | --- |
| Counters, snapshots, fields | `papilio_redis.store.String` for atomic values and counters, `Hash` for field updates. Flat `@store.model` records work without `models`. That extra supports `JsonCodec` and typed `Json`. Native JSON commands need server support. |
| Membership, ranking, events | Check `store.Set`, `ZSet`, `List` or `Stream` according to ordering, consumption and replay. Check native `Geo`, `TimeSeries` and probabilistic stores only where supported. |
| Rate, concurrency, pacing | In `papilio_redis.algo` check `TokenBucket` or a window algorithm for admission, `Semaphore` for expiring permits and `Pacer` for spaced starts. Release permits on exit. Expiry cannot stop running work. |
| Duplicates and retries | `claim` reserves a key for a TTL. Use `Idempotency` for pending and completed results with a request fingerprint. A reservation alone cannot prove completion or guarantee a durable effect. |

For a leaderboard use a sorted set. For reusing a product read use cache
semantics. Avoid a second pool when both use the same compatible connection.

### Use papilio-graph for relationships

For a finite snapshot, inspect `graph` and `tree` from `papilio_graph.algo`.
For example, build `graph.from_edges(edges, directed=True)` and call
`shortest_path(source, target)` on the result. Check direction, weights,
disconnected nodes and whether the caller needs traversal or a path.
The `algo` extra works without Neo4j.

For persistent relationship queries on Neo4j, select `papilio_graph.neo4j.aio`
or `papilio_graph.neo4j.sync` to match the caller. Inspect `Node`, `Rel`,
`prop`, `rel`, `Path`, `tx` and `batch` as needed. Keep connection lifetime in
composition and schema changes in deployment. Check `neo4j-dishka` for
container-owned connections and `neo4j-spatial` for spatial properties.
Keep ordinary relational joins with the existing repository.

### Use papilio-vector for similarity retrieval

Check embedding ownership, model version, vector dimensions, distance metric
and authorized filters before selecting a collection. The application owns
embedding and ingestion decisions. Keep exact lookups in the source store
and use the selected text search integration for lexical ranking.

- Chroma — inspect `papilio_vector.chroma`, `Record` and `Collection.query`
  with `query_embeddings`, `where` and `n_results`. Keep one hit group per
  query. Use `AsyncChroma` for native async HTTP.
- Qdrant — inspect `papilio_vector.qdrant`, `Point`, `Filter` and
  `Collection.query` with `query_filter` and `limit`. Read `.points` on the
  response. Check `hybrid` only for dense and sparse ranking together.

Provision collections explicitly. Bind them at startup and inject only
the collection a feature needs. Check the selected adapter's `dishka`
module for providers. Apply permission filters before ranking. Test that
a closer forbidden record stays excluded and an empty result stays empty.
