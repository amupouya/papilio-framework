# Choosing and measuring a faster path

Keep the same inputs, correctness guarantees, concurrency and dataset when
comparing options. Start with the simplest native path matching the contract.
Move work only after locating the cost or when the product requires a
different lifetime, such as durable work after the HTTP response ends.

| Scenario | Start here | Check before adding a tool |
| --- | --- | --- |
| Primary-key read or a selective list | Use an indexed SQL query and project only the fields needed. | Count SQL statements, inspect the plan, and distinguish slow execution from pool wait. Batch repeated reads to address N+1. |
| Repeated expensive read | Measure direct latency and the expected hit rate. Use a cache where the staleness contract permits it. | Redis adds network and serialization on hits and can add more work on misses. Check hit/miss latency, key churn and invalidation. In-memory cache avoids network and stays process-local. |
| Catalog text, semantic retrieval or relationship traversal | Use the store whose query model fits. SQL filters, Typesense or Elasticsearch facets/text, Chroma or Qdrant similarity, and Neo4j path queries solve different tasks. | Measure with realistic authorized filters and a bounded result set. Account for indexing lag, embedding calls, result materialization and index synchronization. |
| A synchronous call from async code | Use a bounded Papilio Tools thread worker if a native async API is unavailable. | Threads can keep the event loop responsive. They usually do not accelerate pure-Python CPU loops under the GIL. Compare event-loop lag and thread-queue wait. |
| Heavy numerical or pure-Python work | Consider Numeric/Wings for typed compatible data or a process pool for isolated CPU work. | Measure cold startup, conversion, copying and serialization as well as computation. Small batches can cost more to send than to compute inline. |
| Durable work or heavy exports | Use Papilio Tasks when the work needs a worker, retries or survival beyond a request. Stream bounded batches for a live export. | Measure broker and queue wait separately from execution. Include redelivery and cleanup in throughput checks. |
| Validation or serialization overhead | Validate external input at the boundary, carry typed values, select the native serializer and project fields once. | Record conversions, response size, memory, p95 latency and any semantic difference. Avoid swapping codecs based only on a tight-loop benchmark. |

Keep external I/O outside short database sessions when possible. APIs that
reuse a request-scoped session can keep a transaction open after the
query returns. Measure connection checkout duration and parallel checkout
count. Increasing pool size without checking database capacity can move
the queue into the database.

A concise benchmark record includes the versions and backend, fixture size,
concurrency, cold and steady-state behavior, p50/p95 latency, throughput
and the relevant resource metric. Record whether throughput changes under
errors, slow clients or backpressure. When the evidence is limited, report
the observation and its range.

[Project Python performance standards](../standards/python-common/performance.md)
· [SQLAlchemy asyncio](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
· [Python asyncio thread offload](https://docs.python.org/3/library/asyncio-task.html#asyncio.to_thread)
· [Redis cache-aside](https://redis.io/docs/latest/develop/use-cases/cache-aside/)
