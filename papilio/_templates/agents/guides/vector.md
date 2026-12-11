# Papilio Vector

Use Qdrant when the feature needs named dense or sparse vectors, hybrid
ranking, payload indexes or explicit collection and alias changes. Use
Chroma for collections of embeddings, documents and metadata with
typed records and native metadata filters. For keyword search, autocomplete
and facets, see [text search](search-vector.md). When a relational query
already owns the data and the access filter, also evaluate Papilio DB's
PostgreSQL pgvector support against the feature's workload.

## Add semantic retrieval to a project

1. Preview `papilio add vector qdrant dishka --dry-run` or
   `papilio add vector chroma dishka --dry-run`. These entries add
   dependencies. Add the collection and provider wiring for your backend.
2. In a modular `docs` feature, put the retrieval contract in
   `apps/docs/contracts/retrieval.py`, use cases in
   `apps/docs/services/retrieval.py`, collection declarations and queries
   in `apps/docs/infra/vector.py`, and the service binding in
   `apps/docs/providers.py`. In Layered and MVC use `apps/contracts/docs.py`,
   `apps/services/docs.py`, `apps/infra/docs/vector.py`, and
   `apps/providers/docs.py`. The [placement map](placement.md) shows where
   transport and task declarations go.
3. Keep typed connection and embedding settings in `platform/config.py`,
   with safe examples in `config.example.yml`. Put app-scoped client
   assembly in `platform/integrations/vector.py`. Both backend modules
   expose `AsyncCollectionProvider(store, *collections)` if the async
   store is already available. If Dishka creates the store, wire the
   collection to that resource in an app-scoped factory. With Qdrant
   use `Guides.bind(store)` and close an owned store via `async with`.
   With Chroma open a declared collection using `await Guides.open(store)`
   and follow the installed SDK's lifecycle for its async HTTP client.
4. Choose the embedding model and dimensions before creating a collection.
   Qdrant uses the vector name, size and distance declared by the
   collection. With Chroma, supply embeddings explicitly or configure
   the collection's embedding function. Keep ingest and query embeddings
   compatible with the collection. Run collection changes as explicit
   provisioning or deployment operations.

## Filter before retrieving

Derive tenant and access constraints from the authenticated caller and
apply them through the backend before top-k ranking. Add any required
visibility or revision constraints to the same query. Give typed service
results only the document ID, score and display data the caller needs.

In the Qdrant adapter, a feature query can take this shape.

```python
from papilio_vector import qdrant as q


class Guides(q.AsyncCollection):
    collection_name = "guides"
    text = q.vectors.Dense("text", size=2, distance=q.Distance.COSINE)


async def find_guides(guides: Guides, vector: list[float], tenant_id: str) -> q.QueryResponse:
    return await guides.query(
        vector,
        using=Guides.text.name,
        query_filter=q.Filter(must=[q.match("tenant_id", tenant_id)]),
        limit=10,
    )
```

The two-dimensional vector is a local example. In Chroma the equivalent
tenant filter is `where={"tenant_id": tenant_id}` passed to
`await collection.query(query_embeddings=vector, where=..., n_results=10)`.
Inspect the native results and preserve their score or distance semantics
when mapping them to the feature contract.

## Ingest and verify

- Read source data and close its DB session before a remote embedding call.
  Schedule indexing after commit if the source change must be durable.
  Store source IDs and revision information in the vector payload. Use
  stable, backend-compatible IDs and bounded upserts so retries converge.
- Define how replacement and deletion remove obsolete chunks. Test retry,
  empty matches, and a cross-tenant record with an identical embedding.
  Verify provisioning, payload indexes or alias operations against the
  selected server when those operations are required.
- Measure embedding latency and cost separately from vector retrieval.
  Compare recall and latency with representative filters and batch sizes.
  Re-embed into a compatible collection when changing models; verify
  results before switching readers.

[Papilio Qdrant](https://github.com/amupouya/papilio-vector/blob/main/docs/qdrant.md)
· [Papilio Chroma](https://github.com/amupouya/papilio-vector/blob/main/docs/chroma.md)
· [Qdrant multitenancy](https://qdrant.tech/documentation/manage-data/multitenancy/)
