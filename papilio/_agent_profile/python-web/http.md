# HTTP, frontend metadata and batch outcomes

## Requests and responses

Use resource and subresource URLs, meaningful HTTP methods, native validation and typed responses in the owning router. Derive authenticated identity and scope from the trusted request context. Check the selected parent in actual data operations. HTTP handlers adapt validated input, invoke the service interface and render its result. Other callers of the same operation use its service directly.

- Synchronous resource creation normally returns 201 and the object actually created. Update returns the object actually updated. Use the operation's real public response schema, including the generated identity and server-produced values the object exposes. Preserve confidential fields as private. Use standard HTTP deletion semantics, ordinarily 204 with no body for a completed deletion with nothing to return. Add a `message_code` where the response needs one. A success code is optional on creation and editing.
- When a request executes a batch, return the actual successful data and errors correlated with individual items. Distinguish rejections from uncertain external outcomes. If every item fails, return a non-success status reflecting the cause and preserve the item errors. Validation or authorization failures affecting the entire request are request-level failures.
- Expose explicit public schemas. Use Papilio's pagination and error handling where applicable. Preserve intentional nested nulls, false, zero and empty lists. Keep omitted values distinct from explicit null on PATCH. Use snake_case error codes/entities and actual field locations. Keep resource/permission filters out of caller-controlled identity inputs.
- For deferred work, return 202 and the tracking reference after [durable acceptance](execution.md#durable-acceptance-and-capacity). Report eventual item outcomes on the tracked operation. For callbacks, webhooks, streams and files, honor the protocol's status, body and media type.
- Document request bodies, authorization, status codes, media types and response types in [OpenAPI](https://spec.openapis.org/oas/v3.1.0.html).

## Bounded responses and optional metadata

Bound each returned collection with an enforced business maximum or a bounded
page. Give an unbounded relationship its own paged path. Keep published
response shapes, stable enum values and authorization rules intact.

When the response includes reference summaries, collect unique IDs from the
actual typed page and any requested filter suggestions. Read summaries in
bulk from the authorized owner, using its cache when available. Keep all
available page references independent of the suggestion limit. Omit a
missing optional summary while preserving the page. Check lookup predicates
and never reveal unauthorized references.

Separate page metadata from filter options. Define the authorized search
domain, applicable filters, ordering and limits for each requested field.
Keep independent options separate from hit selection and pagination. See
[search scope](data.md#search-in-sql-and-elasticsearch).

## Opt-in product conventions

Apply only the conventions the product adopts. Preserve each existing
adopter's wire contract, including field names, limits and ordering.

- For Persian enum metadata, keep the stable value on each row. When the
  project uses `FaStrEnum`, read the label from the owning member's `.fa`.
  Distinguish selectable values from historical display values.
- For a five-suggestion picker, return up to five ordered suggestions per
  searchable filter in `meta.filters`. Browse can continue after that prefix.
  Label search still covers all authorized options, including the prefix.
  Use the agreed browse and search routes. A page referencing twelve brands
  still receives all twelve available summaries.
- For sliders, supply range bounds only when requested. Use the specified
  filter scope within the fully authorized domain. Omit redundant controls
  for a dimension already fixed by the route.
