# Shared engineering workflow

## Project instructions

Start with the project's agent instructions and [guide index](../README.md).
Resolve guide links relative to the file containing them. Keep agent
entrypoints short and maintain each rule in its topical guide.
Keep project decisions, dependency pins, supported versions and verification
commands with the project. Exclude private guidance locally and keep runtime
and build inputs independent of it.

Write code and engineering guidance in English. Discuss decisions with the
owner in Persian.

## Decisions and scope

- Read the latest approved project decisions, applicable guides and current
  state before editing. Identify the caller, owning capability, typed
  inputs and results, required I/O, resource lifetime and observable check.
  Inspect existing facilities and the installed contract before adding one.
- Use historical code and tests to discover real consumers, behavior and
  durable data. Investigate defects and repeated manual work before carrying
  a pattern forward. The latest approved decision governs the design.
- Resolve routine reversible choices locally. Recheck unexpected complexity.
  Ask one focused question when the remaining choice affects data meaning,
  behavior, ownership, durability or material cost. Give a recommendation
  and its impact on callers. Continue independent work.
- Work within the requested scope. Preserve other sessions' changes,
  staging, processes and data. Deliver small verified increments through the
  project's agreed publication policy. Use the
  [verification guide](verification.md) for evidence.
