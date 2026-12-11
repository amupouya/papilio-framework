# Python and capability ownership

## Paths a developer can predict

Keep application capabilities under the project's source root in `apps/`. Use a business group when it helps locate several related capabilities. Use short paths inside each capability. Process entrypoints live in `entrypoints/`, composition and lifecycle in `bootstrap/`, shared infrastructure registrations in `bootstrap/providers/`, and typed runtime configuration in `settings/`. Inject the specific setting a service needs. Authentication does not own application configuration.

The following inventory gives each file a purpose. Create files only when that purpose exists.

| Inside a capability | Contents |
| --- | --- |
| `domain/db.py` | Mapped database models defined once. Configure native model and migration discovery for the installed version. |
| `domain/resources.py`, `enums.py` | Message text, stable codes and entity keys in resources. Enum declarations in enums. |
| `domain/inputs.py` | Input DTOs, their declarative field constraints and any local annotated input aliases. |
| `domain/data.py`, `types.py`, `models.py` | Dataclasses, TypedDicts and Pydantic models respectively. Use the representation that makes the actual handoff simplest. Put typed adapter payloads and results here too. |
| `interfaces/services.py` | Small public service Protocols for real callers. |
| `interfaces/postgres.py`, `redis.py`, `es.py`, etc. | Protocols for the adapters the service actually consumes. Name other files for the technology, such as `httpapi.py`, `grpc.py` or `s3.py`. |
| `services/` | Files named for the work, such as `issue.py`, `read.py`, `verify.py` or `search.py`. Put business validation functions in `validators.py` when they need a separate owner. |
| `infra/` | Direct technology files such as `postgres.py`, `redis.py`, `es.py`, `httpapi.py` or `grpc.py`. Add local `sql.py`, `dsl.py` or `mappers.py` when real expressions or conversions justify extraction. |
| `routers/`, `tasks/` | HTTP handlers in `admin.py` and `public.py` where needed, HTTP response schemas in `resp.py`. Use `hooks.py` or `callback.py` for an applicable external interaction. Keep native task handlers thin. |
| `providers.py` | Capability-level DI registration using the installed framework. |

Group by responsibility. A verification service can need both HTTP and PostgreSQL. Those adapters can sit together. Split a capability when work has acquired an independent purpose, lifecycle, consumers or persistence that makes it hard to find and change. For example, search, detail and pricing can become independent owners within a product group. A new table, a third method or a second transport alone does not determine the split. Choose names the team would search for. Avoid blanket command/query layers, generic records, a package per verb and nested directories inside each layer.

Other capabilities call the smallest applicable public service interface. Within one application an infra reader may reference another capability's mapped classes from `domain/db.py`. Keep its SQL, mappers, inputs, read results and adapters private. A mapper maps its owner's data. Keep `shared/` for facilities with genuinely identical behavior and ownership across consumers. Similar lines in two workflows can stay local when they can change independently. A process-owned connection pool can be shared without combining business operations.

## Contracts and Python style

- Use short descriptive snake_case module/function names, PascalCase classes, I-prefixed Protocols and UPPER_SNAKE_CASE constants. Public `entity` and `message_code` values use lowercase snake_case. Import definitions directly from their owners. Keep package initializers empty or limited to a docstring.
- All code must type-check. Annotate contracts, implementations, inputs and results. Model absence, collections, async iterators and errors honestly. Use `async def` for awaited work. A synchronous factory that returns an async iterator stays synchronous. Resolve unknown SDK data at the adapter. Keep configured Ruff and Pyright checks effective. Fix typing problems at their source rather than hiding them with an ignore, a broad cast or a relaxed configuration.
- Keep simple trusted arguments as ordinary Python parameters. For related inputs with the same fields **and semantics**, define the common fields once in an input base and derive the specialized inputs. Keep differences in the concrete inputs, including PATCH presence and nullability. If two contracts merely look alike, keep them independent. Pass an already validated input through when its contract fits.
- Prefer plain module functions for stateless checks and calculations. Import the module and call its function. Give a class a provider when it needs injected dependencies, state or lifecycle. Keep static-method containers and speculative base classes out of simple paths.
- Keep domain declarations free of service imports, I/O and executable business policy. Native constraints and annotated field types describe inputs. Place required transport-specific validation hooks at the input boundary and business checks in the owning service. Keep the distinction between absent, null, zero, false and empty. Use the installed framework's native PATCH handling, error locations and validation facilities.
- Return typed dataclasses for plain internal data, TypedDicts for actual dictionary contracts, and a Pydantic model when its native reading or encoding makes the implementation simpler. Fixed-shape dataclasses can use slots. Freeze a value when it is semantically immutable. Validate incoming boundaries once. Map a real change in shape explicitly. Keep models declarative and avoid custom serializers or repeated dump/validate cycles.
- Write short orchestration in services. Keep direct SQL and protocol calls in infra. Preserve exception causes and cancellation. Prefer one clear return when natural. Await into a meaningful result variable instead of using `return await`. Main service and infra operations use Google-style docstrings describing arguments, returns, relevant absence, units and meaningful exceptions.

## One call at a time

When a function needs the result of another call, assign that result to a meaningful local variable first. Apply this to synchronous functions, awaited calls, constructors and method calls passed as positional or keyword arguments throughout authored Python code. A value used once still deserves a name that explains its role. Keep each evaluation in the branch, iteration or transaction where it belongs. When an API accepts a callback, pass the callable itself and let its owner invoke it. Preserve native framework declarations that require a specific signature.

```python
summary = await brands.read(brand_id)
payload = codec.encode(summary)
await store.put(brand_id, payload)
```
