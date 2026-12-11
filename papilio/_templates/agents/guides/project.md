# Project layout and startup

`app.py` opens the project CLI. `cli/` runs configured native processes.
`platform/` owns application assembly, shared providers and lifespan.
`apps/` owns feature declarations and business behavior.

| Layout | Where a feature goes |
| --- | --- |
| Modular | `apps/<feature>/api`, `contracts`, `domain`, `services`, `infra` and `tasks` as used. Put registrations in the feature's `providers.py`. |
| Layered | Add feature modules or packages to existing sibling layers. Keep the route under the API layer and the concrete service in the service layer. |
| MVC | Use controllers for transport entrypoints, models for persistent state, views for presentation, and providers for assembly. |

Use `papilio add app NAME --dry-run` to see the generated files.
The [placement map](placement.md) covers module, settings, provider and test
locations for new capabilities. Read
`discovery` in the active configuration to see which roots and section names
the project loads. Router, provider and tool discovery belongs to startup.
Read [the settings guide](https://github.com/amupouya/papilio-tools/blob/main/docs/settings.md)
for configuration sources. `PAPILIO_CONFIG` selects the local configuration
file. Defaults and public placeholders belong in the sample configuration.

Keep HTTP request and response models at the transport boundary and use the
selected framework's native router and Papilio API result/error contracts.
Resolve a durable operation's caller, authorization and transaction owner
before adding repository or background work. Follow the
[HTTP standards](../standards/python-web/guides/http.md) and the
[shared operation contracts](../standards/common/contracts.md).

Register clients and pools at their native app/process scope and close them
at that owner's shutdown. Capture only the inputs a job needs. Start workers
and schedulers as their own configured processes and use the selected
broker's native acknowledgement, retry and scheduling behavior.
