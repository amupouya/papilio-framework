---
name: papilio-vector
description: Add or change embeddings, semantic retrieval, RAG, vector ingestion, tenant filters and collection deployment with Papilio Vector for Qdrant or Chroma.
---

# Papilio vector workflow

Read [the vector scenarios](../../../guides/papilio/vector.md) and
[where to add each part](../../../guides/papilio/placement.md). Check the
installed backend's native collection types, provider and client lifecycle.

- Use the feature contract and service for retrieval policy. Put collection
  definitions and native queries in the feature adapter and shared client
  wiring in platform.
- Keep embedding calls outside database transactions. Use compatible
  vectors, bounded upserts, stable IDs and an explicit revision policy.
- Apply caller authorization before ranking. Check tenant isolation,
  revision replacement, retrieval quality and the latency of each I/O step.
