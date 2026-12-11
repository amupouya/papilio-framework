---
name: papilio-security
description: Use Papilio Security and Papilio API for passwords, JWT and refresh tokens, authorization, TOTP, recovery codes, signing and webhook verification.
---

# Papilio security workflow

Read [security scenarios](../../../guides/papilio/security.md) and the
[HTTP guide](../../../guides/papilio/http.md). Inspect the installed credential
or signature verifier before constructing a new policy.

- Specify the trusted issuer, audience, algorithms or webhook contract as applicable.
- Separate verification from authorization over the resource and think through durable replay or recovery state.
- Keep secrets out of examples, logs and errors. Test valid data, invalid credentials and insufficient permissions independently.
