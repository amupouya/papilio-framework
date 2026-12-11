# HTTP endpoints and response contracts

Read this guide for native FastAPI or Litestar routes, authentication
dependencies, pagination, uploads and delivery of large responses.

| Scenario | Papilio API path | Verification |
| --- | --- | --- |
| Create or update one resource | Validate the input at the route. Call a typed service. Return `Result[T]` or `ResultMeta[T, M]` with the HTTP status that matches the operation. | Check status, payload and permission failure. |
| Invalid input or a state conflict | Raise a named Papilio HTTP error. With `error_handlers()`, inspect `error.code`, `error.issues` and the HTTP status. Keep storage error details at the server boundary. | Exercise validation, a conflict and a missing resource. Check headers. |
| Independent batch items | Return `PartialResult` with typed `ItemError` entries and stable positions. For an atomic batch, raise a failure for the rolled-back operation. | Cover partial completion and rollback independently. |
| Paginated collection | Use the native offset or cursor integration and return `Page`. Cursor pages need a stable ordered key and the same authorized filters on each request. | Exercise first, last and empty pages, ties, and an invalid cursor. |
| File download or event stream | Use the framework's native streaming or file response and its resource lifetime. | Test headers, content and early cancellation. |

Resolve native dependencies at the HTTP boundary. Derive account and tenant
filters from verified identity and resource policy. Validate incoming
bodies once, then carry typed values through the service. At egress, project
the fields the response needs. Check for additional queries and response
serialization when a list endpoint grows.

Treat upload metadata, filenames and declared content types as input. Apply
size limits before materializing large bodies. Preserve native status, media
type and headers through file and streaming responses. Use the
[performance guide](performance.md) when balancing payload size and streaming.

[Papilio API responses](https://github.com/amupouya/papilio-api/blob/main/docs/responses.md)
· [Papilio API errors](https://github.com/amupouya/papilio-api/blob/main/docs/errors.md)
· [FastAPI response models](https://fastapi.tiangolo.com/tutorial/response-model/)
· [Project HTTP standards](../standards/python-web/guides/http.md)
