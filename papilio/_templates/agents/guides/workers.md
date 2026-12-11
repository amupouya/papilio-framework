# Workers, scheduling and durable delivery

Use the native integration selected in the project. Open the corresponding
Papilio Tasks guide for the broker, CLI, result backend and scopes.

| Scenario | Starting point |
| --- | --- |
| Run a background command, possibly with a result or schedule | Taskiq app and router. Keep workers and scheduler processes separate. |
| Publish an event to independent subscribers | FastStream native app and typed event/router. Use the broker's delivery and redelivery policy. |
| Coordinate existing Celery jobs or use Canvas | Native Celery declarations and broker/result configuration. |
| Publish an event that must survive a committed DB write | The configured transactional Outbox, its relay and a duplicate-aware consumer. |

Publish a small typed message with stable resource identity. The worker
obtains its own DI resources and opens a short database scope when needed.
A broker handoff does not carry the web request's session. Record worker
registration and process names in the project's `platform/` and
`cli/Procfile` according to the active recipe.

Define the retry owner, backoff and permanent failures.
If redelivery can happen after an effect succeeds, make the effect safe to
repeat or reconcile by a stable event/request identity. Use the installed
Inbox adapter when its storage contract fits. Schedule with an explicit
timezone and test overlapping runs and missed triggers if the operation
depends on them.

For a feature such as sending an invoice after payment, persist the payment
change and outbox record together. Read their outcome after commit through
the relay. Keep email or HTTP work outside the database transaction.
Exercise publish/consume against the selected broker and test duplicate
delivery and rollback of the original write.

[Papilio Tasks guides](https://github.com/amupouya/papilio-tasks/tree/main/docs)
· [AWS transactional outbox guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
