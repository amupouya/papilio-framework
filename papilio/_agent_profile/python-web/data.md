# Data access

## PostgreSQL

Keep the selected database and check the project's resolved stack first.
For Papilio, use the [data guide](../guides/data.md)
to choose existing model, repository and session facilities. Apply the SQL
techniques below within those contracts. When available, consult
`supabase-postgres-best-practices` for PostgreSQL-specific work. In all cases
check the actual schema, access model and driver behavior.

1. Start from the operation's question, route scope, required fields, cardinality, ordering and actual bounds. Detail, list, search, options and reports each own the reads needed for their contract. Share a statement only when its data, meaning and access scope really match. If a consumer needs to add or remove a join, filter or section to make another consumer's query fit, give the new question its own read.
2. Read a single resource by its identity and scope. Use a scalar or mapping result with the correct cardinality, such as `scalar_one_or_none()` or `mappings().one_or_none()`. Preserve a real uniqueness violation. Do not fetch a batch and pick `rows[0]` or `next(iter(...))` when a native single read is available. Bulk reads and writes use set operations. See [execution](execution.md) for providers lacking one of these shapes.
3. For a custom SQL read, use a simple select when it supplies the answer. For mapped relationships the output needs, consider `joinedload` for one reference and `selectinload` for a collection. Use `EXISTS`, a count or a narrow projection when that is the fact requested. For a detail with independent children, several bounded reads can be clearer and cheaper than multiplying rows in one large join. A single query per field is equally inappropriate. Materialize results before the SQL scope closes.
4. A product and its bounded list of variants can appear together in detail. A product with no variants still exists. A potentially unbounded collection gets its own paged route. Check the actual domain maximum before introducing paging. Read the one product through its own reader. Mapping a batch of search hits into a detail changes the contract.
5. Scope the actual SQL predicates to the authorized customer, parent or collection. Apply a stable order including a tie-breaker to pages. Apply per-parent limits per parent where that is the contract. Define bulk ordering, duplicate IDs and missing outcomes at the operation boundary. Empty inputs can skip I/O. Map row labels to typed fields directly and preserve meaningful null, zero and empty values.
6. Preserve keys, foreign keys, uniqueness, stored units, numeric precision, indexes and actual transaction boundaries. Use conditional mutations for competing state changes when correctness requires them. Use the authoritative data for writes. Choose locking or stronger isolation only for a concrete concurrency risk and the guarantee the operation needs. A multi-query display alone requires neither. Protect access and integrity in the actual mutation.
7. Index real predicates, joins and ordering. Inspect query plans on representative isolated data when cost becomes a concern. Check row multiplication, N+1, transferred bytes, round trips and pool use. Fewer SQL statements alone do not prove a faster read. Migration histories, dependencies and schema rollout follow the project's selected owners. Verify affected migrations on isolated data.

## Search in SQL and Elasticsearch

Use the same observable search contract for either backend. A customer's orders start in that customer's authorized collection. A brand route starts with that brand. A global product route has its own wider scope. The same field can fix a domain in one route and be an optional selection in another.

| Read | Domain | Additional restrictions |
| --- | --- | --- |
| Hits and matching total when returned | The authorized route domain | Apply search text and selected filters. Page and sort the hits. |
| Requested filter options, counts and range bounds | The same authorized domain | Apply each field's declared scope. Independent options ignore selected hit filters, paging and hit ordering. |
| Browse options | The requested filter in that domain | Use stable ordering and a bounded limit. Honor the agreed continuation point. |
| Search option labels | The requested filter in that domain | Search the complete authorized set of matching labels, including any previously suggested options. |

Compute only requested metadata. A scoped SQL query can answer related
questions such as both endpoints of a range. In Elasticsearch keep ownership,
visibility and route restrictions in the base `bool.filter`. Use `post_filter`
for selections affecting only hits. Free text in a top-level query also
narrows aggregations. Separate hits and aggregations when needed to preserve
scoring and metadata scope. Retain authorization even for global aggregations.
Check nested predicates when multiple conditions must match the same variant.

Apply the promised ordering **before** limiting candidates. When labels live
elsewhere, sorting a limited set of IDs by label can miss earlier matches.
Select candidates where both authorized membership and ordering are known.
Check distributed bucket counts and ordering before promising exact counts.
See [Elasticsearch terms aggregation](https://www.elastic.co/docs/reference/aggregations/search-aggregations-bucket-terms-aggregation)
and the [opt-in UI conventions](http.md#opt-in-product-conventions).

## Caching

- Consider caching for frequent reads of stable settings or expensive detail snapshots. Keep the decision visible in the owning read service. Use its configured cache adapter. Each capability owns its cache representation, keys, codec and lifetime. Use one [codec appropriate to the payload](stack.md#json-at-actual-boundaries). A mapper, when useful, maps only that owner's data.
- When a hit promises to avoid SQL, return the value before acquiring SQL resources for the cached read. On a miss or temporary connection failure, call the authoritative reader within its required request scope. Populate from a successful read when the cache is available. For bulk, read cached values together, fetch only missing identities with one set path, then assemble results in the service's promised order. Handle unexpected corruption according to the actual storage contract and preserve cancellation. Keep read-through explicit in the service.
- The write owner forgets the affected keys **after the outer transaction commits**. A service method returning successfully is insufficient when the caller owns the transaction. Reuse the native boundary or coordinate at the real outer owner. Avoid bespoke decorator families, cache-owner protocols, generic registries or invalidation on rollback.
- A product can cache the expensive stable detail while storing only reference IDs for brand and category, including in its search document. Reference owners cache the summaries the frontend actually needs. A brand rename invalidates its summary. Filter counts and range statistics belong to the relevant search domain. Include every visibility or scope dimension that changes the cached answer.
- Frequently changing gold or currency rates can also justify caching because many reads occur between updates. Keep the freshness of the rate distinct from the stable product snapshot. Choose refresh and expiry from the actual pricing contract.
