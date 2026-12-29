# Logging and monitoring (LOG) [M]

Applies when: the project runs as a server or hosted backend that someone operates.
Look for: `pino`, `winston`, `console.log` in server code, Sentry or other error trackers, audit tables, alert rules.
Skip when: library, desktop or command-line program, or a local service on the user's own machine; LOG-3 still applies to anything that writes logs.

- LOG-1 Log: logins (success and failure), authorization failures, validation failures, admin and privilege changes, security setting changes, payments, security control failures, AI actions.
- LOG-2 Each entry: UTC time, source, user or service identity, action, target, result, request ID. Structured format. Synchronized clocks.
- LOG-3 Never log passwords, tokens, keys, card data or full personal data. Hash or mask identifiers and session IDs.
- LOG-4 Encode logged values (INJ-10). Send logs to a separate, append-only, access-controlled store.
- LOG-5 Alert on: spikes of failed logins, password spraying, impossible travel, privilege changes, circuit breaker open, canary triggers, unusual data volume.
- LOG-6 Define retention and review. Test that alerts fire.

## Tests

no stack traces or internal detail in responses; security events are logged; no secrets or personal data in logs; injected line breaks do not forge entries.

## Read more

- [V16 Security Logging and Error Handling](../reference/asvs-5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md)
- [Logging](../reference/cheatsheets/cheatsheets/Logging_Cheat_Sheet.md)
- [Logging Vocabulary](../reference/cheatsheets/cheatsheets/Logging_Vocabulary_Cheat_Sheet.md)
