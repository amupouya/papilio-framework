# Settings, batch data, files and locale

## Boot with typed settings and discovery

Use Papilio Tools `Settings` and `SettingsConfigDict` for the selected
configuration format. Put defaults and public options in configuration
models and the sample file. Use the installed `SettingsProvider` to share
the validated snapshot through Dishka. Verify the selected file format,
environment overrides and typed nested sections.

Discover only declared modules and exports during startup. Use
`from_path`, `load_modules` and `objects` for the configured sections;
the project owns their search roots and registration order. Importing
features declares them. Activate clients and processes through platform
lifecycle ownership.

## Import typed records and report row issues

Choose Papilio Tabular for Excel, delimited CSV/TSV or JSON Lines. Give the
reader a typed row model, consume streaming rows or bounded batches, and
keep a stable row position. Apply domain validation with
`papilio_tools.validators.validate_each` when each row can be accepted or
rejected independently. Use a typed mapping with `mapper.to()` if source
and destination have different shapes. Build reusable bindings once.

In an async application use native async file methods where the adapter
provides them. Put blocking Excel work outside the event loop in a bounded
thread job. Use Papilio Tools' process support for measured heavy
pure-Python CPU work when serialization and process lifetime fit. Keep
incoming streams, open DB sessions and native clients in their owning
process and scope.

Return row-level issues to the caller or persist an import report. Commit
bounded DB batches after validation and define the retry or duplicate
policy. See [HTTP batch semantics](http.md) when the endpoint exposes
partial success. Preserve accepted/rejected row counts, line positions
and streaming behavior in tests.

## Format by language and calendar

Keep timestamps and domain quantities in their operational representation.
Choose a locale at the caller boundary and apply Papilio Locale to display
numbers, calendars and dates. Parse localized text only where the input
contract calls for it. Verify time zones, digit formatting and calendar
boundaries for the selected language. Rich terminal presentation, status
and logs belong to Papilio CLI and the project's native command.

[Papilio Tools](https://github.com/amupouya/papilio-tools/tree/main/docs)
· [Papilio Tabular](https://github.com/amupouya/papilio-tabular/tree/main/docs)
· [Papilio Locale](https://github.com/amupouya/papilio-locale/tree/main/docs)
· [openpyxl optimized modes](https://openpyxl.readthedocs.io/en/stable/optimized.html)
