# Graph models, queries and algorithms

## Persist and traverse relationships

Use Papilio Graph's Neo4j integration for typed nodes and relationships
persisted in a database. Choose the sync or async adapter to match the
caller. Give an app-scoped connection provider ownership of the driver, and
keep native sessions around queries and transactions only.

Use model queries for straightforward node access. Use native,
parameterized Cypher for a path or projection with selected columns.
Specify the target database when opening a native session. Return a
materialized typed result for small operations. For large reads, consume
`session.run()` inside the session, with bounded fetch sizes and explicit
limits when the operation has a result cap. Resolve paths with Papilio's
`Path` when the caller needs typed nodes and relationships.

Use constraints for stable graph identities before importing or updating
edges. Plan schema changes explicitly, batch writes with the installed
batch API, and keep a retried transaction free from external side effects.
Verify traversal direction, a disconnected node, query cardinality,
transaction rollback and a repeat of the same import.

## Analyze an in-memory graph

Use `papilio_graph.algo` for a bounded snapshot and a calculation such as
connected components, shortest paths or tree queries. Preserve node
identity when mapping results back to the application. Record whether the
graph is directed and which weights belong to the requested algorithm.
For substantial snapshot construction or CPU work, measure it and use the
project's bounded worker strategy when required.

[Papilio Graph queries](https://github.com/amupouya/papilio-graph/blob/main/docs/neo4j-queries.md)
· [Papilio Graph algorithms](https://github.com/amupouya/papilio-graph/blob/main/docs/algo.md)
· [Neo4j query parameters](https://neo4j.com/docs/python-manual/current/query-simple/#query-parameters)
