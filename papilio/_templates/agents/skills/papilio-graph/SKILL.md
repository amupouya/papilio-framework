---
name: papilio-graph
description: Model and query graphs with Papilio Graph. Use for Neo4j relationships, parameterized Cypher, graph migrations or schema plans, imports and in-memory graph algorithms.
---

# Papilio graph workflow

Read [graph scenarios](../../../guides/papilio/graph.md). Decide whether the
feature needs persisted relationships or algorithms on an already available snapshot.

- Locate typed node and edge declarations and confirm the selected sync or async connection.
- Bind query parameters and keep results inside the native session until projected or consumed.
- Test traversal direction, missing paths, materialization bounds and retry behavior for writes.
