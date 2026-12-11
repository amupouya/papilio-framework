---
name: papilio-search
description: Build keyword search, autocomplete, facets, filtering, aggregations and index updates with Papilio Search for Elasticsearch or Typesense.
---

# Papilio text search workflow

Read [text search scenarios](../../../guides/papilio/search-vector.md) and
[where to add each part](../../../guides/papilio/placement.md).
Choose the backend by query requirements before writing a repository.
For Qdrant, Chroma and embedding-based retrieval, see the
[vector guide](../../../guides/papilio/vector.md).

- Locate the typed index or collection definition and the native client lifecycle.
- Apply authorized filters before retrieval. Keep ordering, cursor behavior, indexing and document revisions explicit.
- Verify representative queries, tenant isolation and real backend behavior. Use the [performance guide](../../../guides/papilio/performance.md) to compare SQL, search and vector costs.
