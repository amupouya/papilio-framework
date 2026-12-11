---
name: papilio-workers
description: Use Papilio Tasks for Taskiq, FastStream or Celery workers, schedules, broker delivery, retries, and transactional outbox or inbox workflows.
---

# Papilio worker workflow

Read [worker scenarios](../../../guides/papilio/workers.md). Inspect the
actual broker, runtime entrypoint and provider scope.

- Identify what commits, what publishes, and who acknowledges or retries.
- Keep background requests independent from the web request's resources. Select an Outbox or Inbox when the installed backend covers the durability contract.
- Verify with the selected broker and test duplicates, partial failures and shutdown where relevant.
