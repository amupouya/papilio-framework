# Cache, Redis and runtime coordination

## Cache read-heavy results

Use `MemoryCache` for one process and `RedisCache` for results shared
across workers. Choose `LayeredCache` when the operation benefits from a
local copy and the application's invalidation contract accounts for other
workers. Give the app scope ownership of the client and cache.

A product lookup can use a cache-aside read with the cache's typed
`cached` operation. Use `cache_many` for a batch, and keep the original
key-to-result mapping. Pick a namespace, key version and TTL from the
feature's staleness contract. Include dimensions such as tenant, visibility
or locale when they change the result. Distinguish a missing value from
a cached false value, zero or null.

Invalidate or update after the authoritative write commits. Keep the
commit inside the decorated operation if using the native invalidation
decorator. For layered caches, decide how other workers learn about a
write. Test both cache hits and misses, fallback behavior, and changes
as seen from a second worker.

## Coordinate across workers

Use Papilio Redis or Valkey with the installed `ClientProvider` when the
application owns a shared client. Use native batches or pipelines where
independence permits. For quotas use the matching `TokenBucket` or
fixed-window algorithm, or Papilio API's configured route rate limiter.
Use Papilio Redis's `Semaphore` for distributed concurrency limits and
`Idempotency` when requests need recoverable replay. Define keys, TTL and
completion behavior before selecting a primitive.

A claim or quota update coordinates callers. Durable effects still need
their own storage and retry policy. For multiple Redis keys, check the
selected deployment's Redis Cluster key-slot requirements. Verify atomic
operations with concurrent clients against an isolated Redis or Valkey instance.

[Papilio Cache](https://github.com/amupouya/papilio-cache/tree/main/docs)
· [Papilio Redis coordination](https://github.com/amupouya/papilio-redis/blob/main/docs/coordination.md)
· [Redis cache-aside pattern](https://redis.io/docs/latest/develop/use-cases/cache-aside/)
