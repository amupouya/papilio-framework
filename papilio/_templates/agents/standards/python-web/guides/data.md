# Data access

## PostgreSQL

Use `supabase-postgres-best-practices` when writing or reviewing PostgreSQL
queries, schemas, indexes and migrations, or investigating query plans, locks
and connection pressure. Apply the relevant guidance to the project's access
model and database.

1. Start from the operation's question, route scope, required fields, cardinality, ordering and actual bounds. Detail, list, search, options and reports each own the reads needed for their contract. Share a statement only when its data, meaning and access scope really match. If a consumer needs to add or remove a join, filter or section to make another consumer's query fit, give the new question its own read.
2. Read a single resource by its identity and scope. Use a scalar or mapping result with the correct cardinality, such as `scalar_one_or_none()` or `mappings().one_or_none()`. Preserve a real uniqueness violation. Do not fetch a batch and pick `rows[0]` or `next(iter(...))` when a native single read is available. Bulk reads and writes use set operations. See [execution](execution.md) for providers lacking one of these shapes.
3. Use a simple direct select when it supplies the answer. For mapped relationships the output needs, consider `joinedload` for one reference and `selectinload` for a collection. Use `EXISTS`, a count or a narrow projection when that is the fact requested. For a detail with independent children, several bounded reads can be clearer and cheaper than multiplying rows in one large join. A single query per field is equally inappropriate. Materialize results before the SQL scope closes.
4. Example: a product and its bounded list of variants can appear together in detail. A product with no variants still exists. A potentially unbounded collection gets its own paged route. Check the actual domain maximum before introducing paging. Read the one product through its own reader. Mapping a batch of search hits into a detail changes the contract.
5. Scope the actual SQL predicates to the authorized customer, parent or collection. Apply a stable order including a tie-breaker to pages. Apply per-parent limits per parent where that is the contract. Define bulk ordering, duplicate IDs and missing outcomes at the operation boundary. Empty inputs can skip I/O. Map row labels to typed fields directly and preserve meaningful null, zero and empty values.
6. Preserve keys, foreign keys, uniqueness, stored units, numeric precision, indexes and actual transaction boundaries. Use conditional mutations for competing state changes when correctness requires them. Use the authoritative data for writes. Choose locking or stronger isolation only for a concrete concurrency risk and the guarantee the operation needs. A multi-query display alone requires neither. Protect access and integrity in the actual mutation.
7. Index real predicates, joins and ordering. Inspect query plans on representative isolated data when cost becomes a concern. Check row multiplication, N+1, transferred bytes, round trips and pool use. Fewer SQL statements alone do not prove a faster read. Migration histories, dependencies and schema rollout follow the project's selected owners. Verify affected migrations on isolated data.

## Search in SQL and Elasticsearch

Use the same observable search contract for either backend. A customer's orders start in that customer's authorized collection. A brand route starts with that brand. A global product route has its own wider scope. The same field can fix a domain in one route and be an optional selection in another.

| Read | Domain | Additional restrictions |
| --- | --- | --- |
| Hits and matching total when returned | The authorized route domain | Apply search text and selected filters. Page and sort the hits. |
| Suggested filter options, counts when needed, range bounds | The same authorized domain | Keep these independent of the selected hit filters, page and hit ordering. Count within the domain defined for the option. |
| Browse options | The requested filter in that domain | Use the filter's stable order, offset and bounded limit. Browsing can start from zero or continue after the five suggested items. |
| Search option labels | The requested filter in that domain | Search all matching labels or other declared searchable fields, including the suggested five. This is a separate route and service operation from browsing. |

In SQL, read each distinct piece of filter metadata with a simple scoped query. The two endpoints of a price slider answer one question and can share one query. In Elasticsearch put domain, ownership and visibility restrictions in the base `bool.filter`. Use `post_filter` for the user's hit filters. Use `aggs` for up to five suggested IDs per searchable filter, the data actually needed, and range bounds. Free text in a top-level query also narrows aggregations. If text should only narrow hits, preserve scoring and domain-wide metadata with an appropriately separated hit and aggregation request when needed. Never let a global aggregation bypass permissions. Verify nested predicates when multiple conditions must match the same variant.

The [HTTP guide](http.md) defines frontend metadata, the five-option limit and complete per-page reference summaries.

For a five-option suggestion, verify the promised ordering **before** limiting the candidates. An ES terms aggregation over IDs cannot select the first five by Persian display label when the label lives only with the reference owner. Sorting those five afterwards cannot recover excluded candidates. In this case let the store with both the domain membership and the ordering data select the suggestions, or use a scoped lookup that provides both. Check distributed bucket counts for the selected aggregation and ordering before promising exact counts. [Elasticsearch terms aggregation](https://www.elastic.co/docs/reference/aggregations/search-aggregations-bucket-terms-aggregation)

## Caching

- Cache frequently read, infrequently changed settings, brands and categories and expensive, relatively stable detail snapshots. Keep the decision visible in the owning read service. Use its Redis interface and adapter. Each capability owns its cache representation, keys, codec and lifetime. Use one [codec appropriate to the payload](stack.md#json-at-actual-boundaries). A mapper, when useful, maps only that owner's data.
- On a hit, return the value without acquiring SQL resources for the cached read. On a miss or temporary connection failure, call the authoritative reader within its required request scope. Populate from a successful read when Redis is available. For bulk, read cached values together, fetch only missing identities with one set path, then assemble results in the service's promised order. Handle unexpected corruption according to the actual storage contract and preserve cancellation. Keep read-through explicit in the service.
- The write owner forgets the affected keys **after the outer transaction commits**. A service method returning successfully is insufficient when the caller owns the transaction. Reuse the native boundary or coordinate at the real outer owner. Avoid bespoke decorator families, cache-owner protocols, generic registries or invalidation on rollback.
- A product can cache the expensive stable detail while storing only reference IDs for brand and category, including in its search document. Reference owners cache the summaries the frontend actually needs. A brand rename invalidates its summary. Filter counts and range statistics belong to the relevant search domain. Include every visibility or scope dimension that changes the cached answer.
- Frequently changing gold or currency rates can also justify caching because many reads occur between updates. Keep the freshness of the rate distinct from the stable product snapshot. Choose refresh and expiry from the actual pricing contract.
