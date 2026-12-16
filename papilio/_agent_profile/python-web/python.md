# Python and capability ownership

## Follow the selected layout

Check `[tool.papilio]` and the nearest working feature. Follow the placement
in the project's agent instructions. Keep existing names and injection
conventions. Add files only for responsibilities the project has. Place
configuration with the process that owns it. Inject the specific setting
a service needs.

Group by responsibility. A verification service can need both HTTP and PostgreSQL. Those adapters can sit together. Split a capability when work has acquired an independent purpose, lifecycle, consumers or persistence that makes it hard to find and change. For example, search, detail and pricing can become independent owners within a product group. A new table, a third method or a second transport alone does not determine the split. Choose names the team would search for. Avoid blanket command/query layers, generic records, a package per verb and nested directories inside each layer.

Call another capability through its public service and public types only for
a concrete use case. Keep private DTOs, SQL, mappers, adapters and concrete
services with their owner. Keep mapped classes private even for reads.

Keep `shared/` for facilities with identical behavior and ownership across
consumers. Similar lines can stay local when workflows change independently.
A process-owned connection pool can be shared without combining business
operations.

## Contracts and Python style

- Use short descriptive snake_case module/function names, PascalCase classes and UPPER_SNAKE_CASE constants. Follow the project's Protocol naming convention. Public `entity` and `message_code` values use lowercase snake_case. Import definitions directly from their owners. Keep package initializers empty or limited to a docstring.
- All code must type-check. Annotate contracts, implementations, inputs and results. Model absence, collections, async iterators and errors honestly. Use `async def` for awaited work. A synchronous factory that returns an async iterator stays synchronous. Resolve unknown SDK data at the adapter. Keep configured Ruff and Pyright checks effective. Fix typing problems at their source rather than hiding them with an ignore, a broad cast or a relaxed configuration.
- Keep simple trusted arguments as ordinary Python parameters. For related inputs with the same fields **and semantics**, define the common fields once in an input base and derive the specialized inputs. Keep differences in the concrete inputs, including PATCH presence and nullability. If two contracts merely look alike, keep them independent. Pass an already validated input through when its contract fits.
- Prefer plain module functions for stateless checks and calculations. Import the module and call its function. Give a class a provider when it needs injected dependencies, state or lifecycle. Keep static-method containers and speculative base classes out of simple paths.
- Keep domain declarations free of service imports, I/O and executable business policy. Native constraints and annotated field types describe inputs. Place required transport-specific validation hooks at the input boundary and business checks in the owning service. Keep the distinction between absent, null, zero, false and empty. Use the installed framework's native PATCH handling, error locations and validation facilities.
- Return typed dataclasses for plain internal data, TypedDicts for actual dictionary contracts, and a Pydantic model when its native reading or encoding makes the implementation simpler. Fixed-shape dataclasses can use slots. Freeze a value when it is semantically immutable. Validate incoming boundaries once. Map a real change in shape explicitly. Keep models declarative and avoid custom serializers or repeated dump/validate cycles.
- Keep orchestration in services and protocol calls in the owning adapter. Preserve exception causes and cancellation. Document non-obvious guarantees, units, side effects, missing results or exceptions. Follow the project's docstring style and omit restatements of an obvious signature.

## Readable operations

Use a name when it clarifies a transformation, an intermediate I/O result,
ordering or a value used again. Keep evaluation in its original branch, loop
or transaction. Direct expressions and obvious returns, including
`return await reader.read(key)`, are fine when the result passes through
unchanged. Pass callbacks directly when the framework schedules them.

Extract a helper for a coherent operation, real reuse or a difficult branch.
Keep a short function readable in one place. A single public method rarely
benefits from a chain of private methods that only forward arguments.
