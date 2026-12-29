# Replay protection (REPLAY) [H]

Applies when: the project receives webhooks, makes service-to-service calls, or has high-value operations. Not required on ordinary browser requests that already have sessions and CSRF protection.
Look for: webhook routes, HMAC or signature verification, `Idempotency-Key`, queue consumers.
Skip when: no webhooks, no service-to-service calls, no money or other high-value action.

- REPLAY-1 Sign the request (HMAC-SHA-256 or asymmetric) over the raw body, a timestamp and a nonce.
- REPLAY-2 Reject timestamps outside a skew window by server clock (max 5 min; default 30 s for high value).
- REPLAY-3 Store each nonce or event ID for the length of the window. Reject repeats.
- REPLAY-4 Order of checks: timestamp, nonce, signature (constant time), store nonce, process.
- REPLAY-5 State-changing operations accept an idempotency key, so a retry has no second effect.

## Read more

- [V2 Validation and Business Logic](../reference/asvs-5.0/en/0x11-V2-Validation-and-Business-Logic.md)
- [Transaction Authorization](../reference/cheatsheets/cheatsheets/Transaction_Authorization_Cheat_Sheet.md)
