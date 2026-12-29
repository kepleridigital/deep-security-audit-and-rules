# Failing securely (FAIL) [H]

Applies when: the project depends on something that can fail while making a security decision (auth service, rate-limit store, payment provider, CAPTCHA).
Look for: `try`/`catch` around auth, signature and payment checks; Redis-backed rate limiters; the global error handler.
Skip when: rarely; FAIL-5 applies to anything that returns errors to a client.

- FAIL-1 If a security decision cannot be made (auth service, signature check, payment verification, CAPTCHA unreachable), deny. Never skip the check.
- FAIL-2 Rate limiter store down: deny sensitive endpoints (login, reset, MFA, payment). Other endpoints fall back to a local in-process limit. Never run unlimited.
- FAIL-3 SHOULD wrap each security dependency in its own circuit breaker (closed, open, half-open) and alert when one opens.
- FAIL-4 Errors never complete a transaction halfway. Roll back.
- FAIL-5 Catch errors at a top-level handler. The client gets a generic message and a reference ID; details go to the log only.
- FAIL-6 Fail-open is allowed only for non-security features (recommendations, analytics).

## Tests

with the rate-limit store, auth service or payment provider unavailable, sensitive requests are denied.

## Read more

- [V16 Security Logging and Error Handling](../reference/asvs-5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md)
- [Error Handling](../reference/cheatsheets/cheatsheets/Error_Handling_Cheat_Sheet.md)
