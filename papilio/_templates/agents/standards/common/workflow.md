# Shared engineering workflow

## Project instructions

Use the profile that fits the deliverable. A product web service, a native
integration service and an importable library have different owners. The
project's local `AGENTS.md` directs Codex to read the selected profile and its
applicable guides. Resolve guide links relative to the file containing them.
Keep agent entrypoints short and maintain each rule in its topical guide.
Keep project decisions, dependency pins, supported versions and verification
commands with the project. Exclude private guidance locally and keep runtime
and build inputs independent of it.

Write code and engineering guidance in English. Discuss decisions with the
owner in Persian.

[OpenAI's AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

## Decisions and scope

- Read the latest approved project decisions, applicable guides and current
  state before editing. Identify the caller, owning capability, typed
  inputs and results, required I/O, resource lifetime and observable check.
  Inspect existing facilities and the installed contract before adding one.
- Use historical code and tests to discover real consumers, behavior and
  durable data. Investigate defects and repeated manual work before carrying
  a pattern forward. The latest approved decision governs the design.
- If confidence about ownership, placement or observable behavior remains
  below **90%** after inspection, hold that part and continue independent
  work. Ask for the specific decision, with a recommendation and its effect
  on callers.
- Work within the requested scope. Preserve other sessions' changes,
  staging, processes and data. Deliver small verified increments through the
  project's agreed publication policy. Use the
  [verification guide](verification.md) for evidence.
