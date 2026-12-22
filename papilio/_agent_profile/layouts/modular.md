## Modular placement

Each app owns a coherent area under `src/<package>/apps/<app>/`.
Inside it, group every section by feature. Product data, types, errors
and domain contracts belong together in `domain/products.py`. Use
`services/products.py`, `api/products.py`, `cli/products.py` and
`providers/products.py` for that feature's operations and interfaces.
Keep infrastructure composition in `platform/` and process entrypoints
in the package's root `cli/`.

Create an app with `papilio add app shop`. Add a capability with
`papilio add feature products --app shop`. Add only sections the app needs.
Task handlers use `stream/products.py`, `taskiq/products.py` or `celery/products.py`.
Split a growing feature file into a package when responsibilities justify it.
Keep repositories, ORM classes and private DTOs inside their owning app.
