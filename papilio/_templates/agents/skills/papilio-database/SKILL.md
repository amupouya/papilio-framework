---
name: papilio-database
description: Use Papilio DB sessions, repositories, transaction scopes, ORM backends and migrations. Use when DB work must release its connection before external I/O or when several writes share a commit.
---

# Papilio database workflow

Read the [database guide](../../../guides/papilio/database.md), then inspect
the installed ORM, dialect and async provider.

- Identify who opens the session, who commits, and which work must leave the session before a slow await.
- For SQLAlchemy, confirm whether a SessionHandler is app-scoped or request-scoped. An app-scoped handler can bound each DB method separately.
- Verify repository behavior on the selected dialect, including transaction failure and migration behavior when those paths change.
