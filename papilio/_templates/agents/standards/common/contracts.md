# Shared operation contracts

Read this guide for product operations that accept external input, touch storage,
or perform work across service boundaries. The language and project guides own
the implementation and the public wire shape.

- Start with the caller, the capability that owns the outcome, typed inputs and
  results, and resources it borrows or owns. Keep the application free to choose
  integrations. Reuse an existing facility when it covers the actual contract.
- Validate and authorize at the real boundary. Carry the authorized target into
  the query or effect. Preserve absent, null, empty, zero and false when they
  have different meanings. Translate external errors where their public meaning
  is decided.
- Give single and group operations their actual contracts. Prefer native scalar
  and set operations for their respective workloads. Define limits, ordering,
  duplicates, missing records and independent or atomic effects. For a provider
  with only single requests, bound concurrency and rate independently and keep
  the result of each attempt. Account for work across replicas.
- Bound collections by contract. Paginate or stream unbounded results. For a list
  with display metadata, resolve the references required by its authorized page.
  A search begins in its authorized resource scope. Keep independent filter
  options separate from result filters and pagination.
- The operation promising atomicity owns the transaction. Complete the effect
  before returning success and invalidate caches after commit. When a committed
  effect and its publication must survive together, use a transaction-backed
  handoff with a stable identity.
- Track acceptance, execution and observable outcome for durable work. Distinguish
  a definite rejection from an unknown outcome after a timeout. Retry only when
  the effect is safe to repeat or the owner can reconcile the previous attempt.
  An independently failed batch item should leave successful outcomes visible.
