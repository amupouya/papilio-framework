## MVC placement

Keep the shared feature root `src/<package>/apps/`. The starter places each
subject's HTTP handlers in `controllers/<name>.py`, data in `models/<name>.py`
and response presentation in `views/<name>.py`. Use the shared layers
`contracts/<name>.py`, `services/<name>.py`, `providers/<name>.py` and
`cli/<name>.py` for its public contract, behavior, Dishka wiring and commands.
Extend these layers in place. Keep global setup in `src/<package>/platform/`.
