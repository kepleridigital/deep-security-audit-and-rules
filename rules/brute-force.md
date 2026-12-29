# Brute force and automated abuse (BRUTE) [C]

Applies when: the project has login, reset, signup, verification codes, or any flow a bot would repeat.
Look for: login and code-verification routes; `express-rate-limit`, `@upstash/ratelimit`, `rate-limiter-flexible`; Turnstile, hCaptcha, reCAPTCHA.
Skip when: nothing is reachable over a network.

- BRUTE-1 Rate limit per account and per IP separately. Defaults: login 5 per 5 min per account; reset 3 per hour; email and MFA verification 5 per 5 min; general API 100 per min per IP (anonymous 30); payments 10 per hour.
- BRUTE-2 Lockout is temporary and progressive (delay grows per failure; default 15 to 30 min after 5 to 10 failures). Never permanent by automation (that is a denial of service against the user).
- BRUTE-3 Count failures per account, so rotating IPs does not help the attacker.
- BRUTE-4 Password spraying: alert when one password is tried across many accounts (default 50 accounts in a short window).
- BRUTE-5 Credential stuffing: challenge logins from a new device (email confirmation or MFA). SHOULD check submitted passwords against breach data.
- BRUTE-6 SHOULD add a CAPTCHA or proof-of-work challenge after 2 to 3 failures. It is an extra layer, never the only one.
- BRUTE-7 SHOULD use device, IP reputation and behavior signals (impossible travel, headless clients, datacenter IPs) to step up verification. Treat them as risk signals, not proof.
- BRUTE-8 Throttled responses return `429` with `Retry-After`.
- BRUTE-9 Protect sensitive business flows (signup, checkout of limited stock, booking) against bots the same way.

## Read more

- [V6 Authentication](../reference/asvs-5.0/en/0x15-V6-Authentication.md)
- [Credential Stuffing Prevention](../reference/cheatsheets/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.md)
- [unrestricted resource consumption](../reference/api-security-2023/en/0xa4-unrestricted-resource-consumption.md)
- [unrestricted access to sensitive business flows](../reference/api-security-2023/en/0xa6-unrestricted-access-to-sensitive-business-flows.md)
