## Modular placement

Each feature lives under `src/<package>/apps/<feature>/` with `api/public.py`,
`contracts/services.py`, `domain/data.py`, `services/read.py`, `providers.py`
and `cli.py`. Wire Dishka in providers. Keep global setup in
`src/<package>/platform/` and process commands in `src/<package>/cli/`.

Add files as needed. Put ORM models in `domain/models.py`, plain DTOs in
`domain/data.py`, services in subject files like `services/files.py` and
PostgreSQL queries in `postgres/files.py`. Use `stream/` or `taskiq/` only
for real handlers. Avoid empty scaffolding and arbitrary limits on tables.

Repositories, ORM classes, concrete services and private DTOs stay inside
their app, even for reads and joins. Several focused classes can share a
file. Isolate `ProductCreate` if only creation needs brand and category
checks. Keep related repo-only reads together. Avoid a class per verb,
table or dependency combination.
