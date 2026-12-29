# Secrets (SEC) [H]

Applies when: always. Every project has or will have secrets.
Look for: presence of `.env*` files and whether git ignores them (never open them); environment reads; `NEXT_PUBLIC_`, `VITE_`, `EXPO_PUBLIC_` values; key-like strings in source; CI secret settings.
Skip when: never.

- SEC-1 No secrets in source, images, client bundles, logs, tickets or prompts. Scan every commit and the git history.
- SEC-2 Load secrets from a vault or environment at runtime, with least-privilege access. Cloud access uses short-lived credentials and roles with only the permissions needed, not long-lived account keys.
- SEC-3 The app refuses to start in production when a required secret is missing or still holds a development value.
- SEC-4 Rotate on schedule (defaults: 90 days; payment and AI provider keys 180 days) and at once after exposure or staff change.
- SEC-5 Generate secrets from a CSPRNG, 256 bits. Use separate secrets per environment and per purpose.

On a user's own machine the environment is not private enough for child processes and service units: see LOCAL-13, LOCAL-37 and LOCAL-59.

## Read more

- [V13 Configuration](../reference/asvs-5.0/en/0x22-V13-Configuration.md)
- [Secrets Management](../reference/cheatsheets/cheatsheets/Secrets_Management_Cheat_Sheet.md)
