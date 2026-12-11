---
name: papilio-cache
description: Use Papilio Cache and Papilio Redis or Valkey for cache-aside reads, invalidation, batch caching, rate limits, idempotency and distributed coordination.
---

# Papilio cache and Redis workflow

Read [cache and Redis scenarios](../../../guides/papilio/cache-redis.md).

- Decide the staleness contract, the scope across workers, and which dimensions belong in a key.
- Place invalidation after commit and use native helpers for batches, quotas or coordination.
- Measure cache hit and miss paths with the [performance guide](../../../guides/papilio/performance.md). Verify concurrent behavior on Redis or Valkey when results depend on it.
