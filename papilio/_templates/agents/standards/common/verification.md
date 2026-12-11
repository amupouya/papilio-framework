# Shared verification rules

- Select tests from the public operation and its failure modes. Check relevant
  ordering, omissions, errors, cleanup, authority and concurrency. Keep assertions
  beside the owner of the behavior. Use unit tests for deterministic logic and
  integration tests to exercise the actual boundary.
- A mock can verify coordination and injected failures. Exercise a real isolated
  backend, protocol or binary when claiming query, transaction, network,
  shutdown, acknowledgement, compatibility or delivery behavior.
- Keep fixtures deterministic and avoid shared runtime data and fixed test
  ports. Stop and clean up only resources owned by the invocation. Run tests
  from the supported consumer entrypoint and distinguish in-process protocol
  tests from tests with a listener, network and credentials.
- Measure equivalent operations with the same inputs, limits, versions and
  correctness semantics. Keep benchmarks representative and report the scope of
  the measurement, including results that contradict an expected improvement.
- For compatibility, check consumer code, wire contracts and durable records
  independently. A passing test against the current producer and consumer leaves
  previous-version compatibility open.
