# Security scenarios

Use Papilio Security for the selected credential or cryptographic operation.
Keep authentication, session state and authorization at the owning boundary.

## Password sign-in

Use `papilio_security.pwd.Passwords` for hashing and verification.
Choose the supported hashing policy for the deployment. Prefer Argon2id
when available and compatible with the project's requirements. Use the async
password provider when the app needs bounded offload. Rehash intentionally
when the policy changes and verification succeeds. Return a public sign-in
failure and keep the raw credential outside logs, validation examples and
persisted error details.

Verify success, rejection, a stored hash from a previous policy, and bounded
work under bursts. Rate limits belong at the chosen identity boundary with
Papilio API. Shared deployments can use a Redis-backed quota.

## Access tokens and refresh rotation

Construct `JwtVerifier` once for the configured issuer and audience.
Specify allowed algorithms and required claims for the issuer's contract.
Choose an explicit token type if the issuer defines one. Configure a trusted
HTTPS endpoint for JWKS. Key lookup can perform synchronous I/O on a miss,
so keep that work bounded and outside database transactions.

Use verified claims for identity and check operation permissions against the
owning resource. For refresh rotation, persist token digests and record
consumption together with issuing the successor. Apply the project's session
revocation policy when detecting reuse. Test expiry, wrong audience, wrong
issuer and a valid token with insufficient permissions.

## Webhooks, recovery and private data

Use the provider-specific verifier for signed webhooks when present.
Verify the exact received bytes before parsing or re-encoding them. Follow
the provider's timestamp and replay rules and keep deduplication at the
consumer's durable boundary. Test known-good bytes, changed bytes and
duplicate delivery independently.

Use the installed `Totp` and `RecoveryCodes` tools for MFA flows.
Treat recovery codes as single-use credentials. Verification and
consumption require durable state when multiple workers may accept requests.
For encryption or signing, select the existing primitive and key-management
provider for the protocol. Keep key material out of committed configuration
and use secret references or environment inputs.

[Papilio Security guides](https://github.com/amupouya/papilio-security/tree/main/docs)
· [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
· [JWT Best Current Practices](https://www.rfc-editor.org/rfc/rfc8725.html)
