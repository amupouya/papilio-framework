# Text search and indexing

## Filtered catalog search

Choose Typesense for a catalog that needs autocomplete, facets and a typed
collection schema. Use the repository's typed search options and the native
facet and filter parameters. Treat sortable and filterable fields as
capabilities of the schema. Review search results on realistic terms,
facet counts and filters for absent or unauthorized records.

Choose Elasticsearch for compound queries, aggregations, highlights or
large indexed document workflows. Use `es.Repo.search()` for a typed page
and `Repo.stmt()` when the request uses the full native DSL. Combine text
clauses with structured filters using the model's mapped fields. For a
stable deep traversal, use the repository's native-backed iteration path
or a point-in-time search with `search_after`. Keep query and ordering
stable and let the owner close the snapshot.

For both backends, keep the index projection and its owning relational
record separate. Use the documented collection/index plan and aliases for
schema changes. Check batch results per item. Publish index updates after
the source transaction commits and retry by stable document ID.

For embedding-based or hybrid retrieval with Qdrant or Chroma, use the
[Papilio Vector guide](vector.md). Use the [placement map](placement.md)
to locate the text index declaration, provider and feature projection.

[Papilio Elasticsearch](https://github.com/amupouya/papilio-search/blob/main/docs/elasticsearch.md)
· [Papilio Typesense](https://github.com/amupouya/papilio-search/blob/main/docs/typesense.md)
· [Elasticsearch pagination](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/paginate-search-results)
