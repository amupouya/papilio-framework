---
name: papilio-web
description: Build Papilio HTTP endpoints and compose FastAPI or Litestar apps. Use for route contracts, dependency injection, feature layouts, uploads, pagination, app checks and platform recovery.
---

# Papilio web workflow

Read [project layout and startup](../../../guides/papilio/project.md) for
placement and lifecycle. Use [HTTP contracts](../../../guides/papilio/http.md)
for responses, batch semantics and streaming.

- Inspect the installed FastAPI or Litestar adapter and the feature's native router.
- Identify input validation, resource policy, service boundaries and the response contract before changing the handler.
- Run the app or layer check and exercise the real HTTP entrypoint. Use the
  [verification guide](../../../guides/papilio/verification.md) for project checks and platform recovery.

Use [CLI and delivery](../../../guides/papilio/cli-delivery.md) for
operator output, logs, or CI notifications.
