# Authentication (AUTH) [C]

Applies when: the project has login, accounts, tokens or API keys.
Look for: login, signup and password reset routes; `next-auth`, `better-auth`, `passport`, `lucia`, `clerk`, Supabase or Firebase auth; `jsonwebtoken`, `jose`; `bcrypt`, `argon2`; code that reads the `Authorization` header.
Skip when: nobody logs in and no credential or token is issued or checked (static site, single-user local tool).

Passwords
- AUTH-1 Minimum 8 characters (15 recommended). Allow at least 64. Any characters allowed.
- AUTH-2 No composition rules (no forced upper, digit, symbol). No forced periodic rotation.
- AUTH-3 Check new passwords against a breached-password set and at least the top 3000 common passwords. SHOULD also block app, company and context words.
- AUTH-4 Allow paste and password managers.
- AUTH-5 Store only with a password hashing function, in this order of preference: Argon2id (min 19 MiB memory, 2 iterations, parallelism 1); scrypt (N=2^17, r=8, p=1); bcrypt for legacy only (cost 10 or more, 72-byte input limit); PBKDF2-HMAC-SHA-256 with 600,000 or more iterations when FIPS is required. Unique salt per password. Never MD5, SHA-1 or a plain SHA-2 hash.
- AUTH-6 SHOULD add a pepper kept outside the database (secrets vault or HSM).

Login and recovery
- AUTH-7 Same response, status code and timing whether or not the account exists (login, registration, reset).
- AUTH-8 Reset and activation tokens: random (CSPRNG), single use, short lived, stored hashed. Reset never bypasses MFA.
- AUTH-9 No default or shared credentials. No undocumented login paths. All paths enforce the same strength.
- AUTH-10 Notify the user on credential change, reset, new device login and repeated failures.
- AUTH-11 Re-authenticate before changing email, phone, password, MFA or recovery settings.

MFA
- AUTH-12 Offer MFA; require it for admins and sensitive apps. `[L3]` Require phishing-resistant hardware-bound factors (FIDO2/WebAuthn).
- AUTH-13 One-time codes are single use. TOTP lifetime max 30 s; out-of-band codes max 10 min. Validate against server time. Rate limit verification.
- AUTH-14 SMS or phone codes only on a verified number and only next to a stronger option. Never SMS-only for `[L3]`.
- AUTH-15 Push approval uses number matching and is rate limited. Backup codes are random, single use, stored hashed. Any factor can be revoked.

OAuth and OIDC
- AUTH-16 Authorization code flow with PKCE (`S256`, never `plain`). `state` is random, single use, bound to the session.
- AUTH-17 Redirect URIs: exact string match against a pre-registered list. No wildcards.
- AUTH-18 Link an external identity to an existing account only when the provider asserts a verified email and the user consents.
- AUTH-19 Authorization codes are single use. Refresh tokens rotate or are sender-constrained, and have an absolute expiry.
- AUTH-20 API keys identify clients, not users. Never use them as user authentication.

Self-contained tokens (JWT and similar)
- AUTH-21 Verify signature or MAC before reading any claim. Allowlist one algorithm family per context. Reject `none`. Prevent symmetric/asymmetric key confusion.
- AUTH-22 Keys come from preconfigured trusted sources. Never follow `jku`, `x5u` or `jwk` headers outside an allowlist.
- AUTH-23 Validate `exp`, `nbf`, `iss` and `aud` on every use.
- AUTH-24 Access tokens are short lived (default 15 min). Provide revocation (deny list or per-user "valid after" time).
- AUTH-25 Never trust role or permission claims from the client. Decide authorization from server-side data.
- AUTH-26 Never store tokens in script-readable browser storage. Use `HttpOnly` cookies.

## Tests

protected routes return 401 without a session, with an expired token and with a tampered token; `none` and wrong-algorithm tokens are rejected; lockout and rate limits trigger; breached and too-short passwords are rejected while long passphrases without symbols are accepted; reset tokens are single use and expire; TOTP and backup codes cannot be reused; responses do not reveal whether an account exists.

## Read more

- [V6 Authentication](../reference/asvs-5.0/en/0x15-V6-Authentication.md)
- [V9 Self contained Tokens](../reference/asvs-5.0/en/0x18-V9-Self-contained-Tokens.md)
- [V10 OAuth and OIDC](../reference/asvs-5.0/en/0x19-V10-OAuth-and-OIDC.md)
- [Authentication](../reference/cheatsheets/cheatsheets/Authentication_Cheat_Sheet.md)
- [Password Storage](../reference/cheatsheets/cheatsheets/Password_Storage_Cheat_Sheet.md)
- [Forgot Password](../reference/cheatsheets/cheatsheets/Forgot_Password_Cheat_Sheet.md)
- [Multifactor Authentication](../reference/cheatsheets/cheatsheets/Multifactor_Authentication_Cheat_Sheet.md)
- [OAuth2](../reference/cheatsheets/cheatsheets/OAuth2_Cheat_Sheet.md)
- [broken authentication](../reference/api-security-2023/en/0xa2-broken-authentication.md)
