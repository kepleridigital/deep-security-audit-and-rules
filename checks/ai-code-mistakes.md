# Security mistakes common in AI-written code

Examples for rule OP-8, used while reviewing code.
Find the topic, then check the code for each listed form and each "looks fixed" case. The rules themselves are in `rules/`, cited here by ID.

Origin and licence: adapted and shortened from [Sec-Context](https://github.com/Arcanum-Sec/sec-context) by Jason Haddix, Arcanum Information Security, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: merged, condensed, partly rewritten and aligned with this knowledge base.

## Quick table

| Pattern | CWE | Look for | Rules |
|---|---|---|---|
| Invented or look-alike package | 1357 | new imports and lockfile entries | OP-7, SUP-3 |
| Hardcoded secret | 798 | key literals, env fallbacks | SEC-1 |
| SQL injection | 89 | query text built with input | INJ-1 |
| Command injection | 78, 88 | shell strings, leading `-` | INJ-4 |
| LDAP, XPath, NoSQL, template injection | 90, 643, 943, 1336 | filters built from input | INJ-3, INJ-6, INJ-11 |
| XSS | 79 | `innerHTML`, raw template output | INJ-5 |
| Missing authentication | 287 | routes without auth middleware | AUTHZ-2 |
| Missing object check (IDOR) | 639 | lookup by request ID | AUTHZ-3 |
| Mass assignment | 915 | body spread into model | AUTHZ-4 |
| Excess data in responses | 200 | whole records returned | DATA-2 |
| Missing rate limit | 307, 770 | login, reset, send, pay routes | BRUTE-1, API-1 |
| Weak password storage | 916 | fast hashes | AUTH-5 |
| Weak randomness | 330 | `Math.random`, time tokens | CRYPTO-5 |
| Weak encryption | 326, 327 | ECB, fixed IV, no MAC | CRYPTO-1, CRYPTO-2 |
| Session fixation | 384 | no regenerate on login | SESS-2 |
| JWT misuse | 347 | decode, no `algorithms`, no `exp` | AUTH-21 to AUTH-25 |
| Missing input validation | 20 | `req.body` used raw | P-3, API-2 |
| ReDoS | 1333 | nested quantifiers | DOS-3 |
| Path traversal | 22 | input in file paths | INJ-9 |
| Unrestricted upload | 434 | client name, no content check | FILE-1 to FILE-4 |
| Insecure temp file | 377 | predictable `/tmp` names | FILE-3 |
| Log injection | 117 | newlines from input in logs | INJ-10, LOG-4 |
| Verbose errors | 209 | stack or SQL text in responses | CONF-1, FAIL-5 |
| Debug in production | 215 | debug flags and routes | CONF-1 |
| Open CORS | 346 | reflected origin | API-4 |
| Missing security headers | 16 | no CSP or HSTS | HDR-1 to HDR-7 |

## 1. Secrets and credentials (CWE-798, 259, 321)

Rules: SEC-1, SEC-2, SEC-3, SEC-4, SEC-5, MOB-10, CTR-3, AUTH-5, CRYPTO-9, LOG-3

Forms
- API key, webhook secret, DB password, JWT secret or private key as a constant, class field or config object. Also in a connection-string builder.
- Credentials in a tracked config file (`config.json`, `secrets.yaml`, `docker-compose.yml`, CI workflow `env:`, Kubernetes manifest).
- Secret in code the browser gets: provider secret key, OAuth `client_secret`, admin password. A browser app is a public client; the secret-using call belongs on the server.
- User-supplied secrets (third-party API keys, tokens) stored as plain columns.
- One static signing secret with no key ID or version, so it cannot be rotated without logging everyone out.

Looks fixed, is not
- Env var with a literal fallback: `env.get("JWT_SECRET") || "dev-secret"`.
- Literal key in the non-production branch (`if isProduction() ... else "sk_test_..."`), or in a test or "quick check" helper that gets copied.
- File deleted or line removed, but the value is still in git history. It must be rotated.
- Dockerfile `ENV`/`ARG`/`COPY` of a secret, even if a later layer deletes it. Use BuildKit `RUN --mount=type=secret` or runtime injection.
- `.env` is ignored but `.env.local`, `.env.*.local`, `*.pem`, `*.key`, `credentials.json` are not.
- Secret out of the source but in logs: a whole config, header map, request or stack trace is logged.
- Secret put into the thrown error text: `"failed with key " + apiKey`.
- Secret in a query string (`?api_key=`), which lands in history, proxy and server logs and `Referer`.
- Key rotation that reads the key version from an unverified payload without checking it against a fixed set.

Grep and look at (list file names and counts only, for example `rg -l` or `rg -c`, never the matching lines, and leave out `.env*` files: OP-6)
- `(password|secret|key|token|credential|api.?key)\s*[=:]\s*["'][^"']+["']` (case-insensitive)
- `sk_live_|sk_test_|whsec_|ghp_|gho_|AKIA|AIza`
- `-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----`
- `(mysql|postgresql|mongodb|redis):\/\/[^:]+:[^@]+@`
- `["'][A-Za-z0-9+\/=]{40,}["']` (noisy; base64 secrets)
- `?api_key=`, `?token=`, `?secret=`, `?password=`; `TODO: move to env`; `password123`, `test123`, `placeholder`
- History: `git log --all --full-history -- "*.env" "*credentials*" "*secrets*"`. Images: `docker history --no-trunc <image>`. Scanners: gitleaks, truffleHog, detect-secrets, git-secrets.
- Report location and kind only, never the value (OP-6).

Correct: read from a vault or the environment at runtime and stop if it is missing. Where the platform offers it, use short-lived identity (cloud IAM role, OS keychain on desktop) instead of a stored password. Wrap secrets in a type whose string and JSON forms print a placeholder.

Review every place a secret can travel, not only where it is defined: constants, config, test files, CI and container files, client bundles, comments, logs, error text, URLs, crash reports.

## 2. Injection (CWE-89, 78, 88, 90, 643, 943, 1336)

Rules: INJ-1, INJ-2, INJ-3, INJ-4, INJ-6, INJ-9, INJ-11, P-3

### SQL (CWE-89)
Forms
- Input joined into query text by `+`, template string, f-string or format call. Numeric fields too (`"price > " + min_price`).
- Table name, column name, `ORDER BY` column or direction, or `LIMIT` built from input. Placeholders cannot bind identifiers: map input to a fixed table of names; parse and clamp limits.
- `LIKE`: a bound `%term%` still lets the user's `%` and `_` act as wildcards (full scans, probing). Escape them.
- Multi-statement execution enabled on the driver, which turns one injection into any number of statements.

Looks fixed, is not
- `WHERE` is parameterized but `ORDER BY`, `LIMIT`, table or column is still interpolated.
- Quote doubling or manual escaping. Rules differ per database, SQL mode and character set (GBK multibyte, backslash handling).
- ORM in use, but a raw-query method gets a string built beforehand. Prisma: the `$queryRaw` tagged template binds values; the same text built as a string does not.
- Stored procedure is called with parameters, but builds SQL with `CONCAT` and `EXECUTE` inside.
- Value came from your own database, queue or another service (second order).
- Checked for quotes, then decoded or Unicode-normalized afterwards (`%2527`, U+02BC).

Grep and look at
- `(SELECT|INSERT|UPDATE|DELETE|FROM|WHERE|ORDER BY).*(\+|\.concat|\$\{|f['"])`
- `execute\s*\(\s*["`'].*\$\{?[a-zA-Z_]`; `.raw(`, `queryRaw`, `multiStatement`, `multipleStatements`
- Test locally (OP-5), only on a `SELECT` you have read or a database you can throw away (see the limits in `attack-inputs.md`): `' OR '1'='1`, `' UNION SELECT null--`, `1' AND SLEEP(5)--`, `%2527`.

### OS commands (CWE-78, 88)
Forms
- Command string run through a shell (`system`, `exec`, `popen`, `shell=True`) with a file name, host or URL in it. `;`, `|`, `&`, `$()`, backticks and newlines chain commands.
- Argument injection: a value that starts with `-` is read as an option (`curl -o`, `curl --config`, `git clone --upload-pack=`, `tar --checkpoint-action=exec=`).
- Input sets environment variables: `PATH`, `LD_PRELOAD`, `DYLD_INSERT_LIBRARIES`.

Looks fixed, is not
- Argument array, no shell, but option injection remains. Reject a leading `-`, validate the format, and put `--` before positionals where the program honours it (not all do).
- Array passed together with `shell=True`, or joined back into one string.
- Extension or metacharacter blocklist instead of an allowlist.

Grep: `(system|exec|execSync|shell_exec|popen|subprocess\.run|os\.system)\s*\(.*(\+|\$\{|f['"])`, `shell\s*=\s*True`, `shell:\s*true`.
Correct: a library call instead of a command; else an argument array with allowlisted values, contained paths and a timeout.
Test locally (OP-5): `;whoami`, `|id`, `$(whoami)`, backticks, `%0a id`; time-based SQL on MSSQL: `'; WAITFOR DELAY '0:0:10'--`.

### LDAP and XPath (CWE-90, 643)
- Forms: filter or XPath built by concatenation, login done as `(&(uid=..)(userPassword=..))` or `user[name=.. and password=..]`. Payloads: `*)(uid=*))(|(uid=*`, `admin' or '1'='1`.
- LDAP filters: escape `\ * ( )` and NUL (backslash first). A value placed in a DN needs DN escaping, which is a different rule set. Authenticate with a bind, not a password filter; anonymous and unauthenticated binds bypass it (LDAP cheat sheet), so reject an empty password before binding.
- XPath: bind variables where the library supports it; else strict allowlist. Stripping one quote type is not enough.

### Document databases (CWE-943)
- Forms: request object passed as the filter; `{username: req.body.username}` where the value is `{"$gt": ""}` or `{"$ne": ""}`.
- Looks fixed, is not: removing only top-level `$` keys (operators nest); checking the string prefix but not the type.
- Grep: `find(`, `findOne(`, `find_one(`, `updateOne(` fed from `req.body` or `req.query`; `$where`.
- Correct: require a scalar of the expected type, and compare the password hash in code.

### Server-side templates (CWE-1336)
- Forms: input concatenated into template source; users supply whole templates (mail, reports). `{{config.SECRET_KEY}}`, `{{''.__class__.__mro__}}` can reach secrets or code execution.
- Looks fixed, is not: HTML-escaping the input (does not stop template syntax); regex removal of `{{...}}`.
- Grep: `render_string(`, `render_template_string`, `from_string(`, `compile(` on a non-constant.
- Correct: fixed templates chosen by name from an allowlist, input passed as data. For user-editable text, replace a fixed list of placeholders or use a logic-less or sandboxed engine.

## 3. Cross-site scripting (CWE-79, 80)

Rules: INJ-5, P-3, HDR-1, SESS-3, AUTH-26

Forms
- Reflected: request values (search term, error message) concatenated or formatted into HTML.
- Stored: names, bios, comments from the database rendered raw. Stored data is as untrusted as a request.
- DOM: `location` or other input into `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`. `<img src=x onerror=...>` needs no `<script>`.
- Attribute: unquoted value; quote breakout; input inside `onclick="f('..')"` or another event handler.
- Script block: value interpolated into a JS string or template literal inside `<script>`.
- URL: input as `href`, `src`, `location =`, meta refresh or post-login return URL, allowing `javascript:` or `data:`.
- CSS: input in a `style` attribute, `<style>` text, `url()` or `@import` (leaks data, restyles for phishing).

Looks fixed, is not
- HTML encoding used in a script, URL or CSS context.
- JSON serialization inside `<script>`: `</script>` in a value still ends the block. Escape `<` as `\u003c`, or put data in an escaped `data-` attribute.
- URL-encoded or HTML-encoded `href` with no scheme check (`javascript:` survives).
- Encoded once on input and stored. Wrong for every other context and double-encoded later. Store raw, encode at output.
- Blocklist of `<script`, `javascript:`, `onerror`: beaten by case, entities, null bytes, other events and nesting (`<scr<script>ipt>`).
- Sanitizer runs only in the browser; the API accepts raw HTML.
- Sanitized, then edited again (BBCode or link replacement, entity decoding) or reused in another context. Mutation XSS: the browser re-parses the output, especially with `svg`, `math`, `foreignObject`, `form` in `table`. Use a maintained sanitizer, a small tag and attribute allowlist, and keep it updated.
- Allowed `<a href>` in sanitized HTML without a URL scheme check.
- DOM clobbering: injected `id` or `name` attributes shadow globals and properties that later code reads (`window.config`, `document.getElementById(key).value`).
- CSP present but with `unsafe-inline`, `unsafe-eval`, or a static or predictable nonce.

Grep and look at
- `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, `new Function`, `setTimeout("`
- React `dangerouslySetInnerHTML`; Vue `v-html`, `:href`; Angular `bypassSecurityTrust`, `[innerHTML]` (sanitized, but check what feeds it)
- Jinja `|safe`; Handlebars `{{{`; EJS `<%-`; auto-escaping switched off
- `href={`, `window.location =`, HTML built with `+` or format strings on the server

Correct: framework auto-escaping and `textContent`. Parse URLs and allow only `http:`/`https:` (and relative paths you mean to allow). Rich text goes through an allowlist sanitizer on the server, or in the browser right before the sink.

Test locally (OP-5)
- HTML body: `<img src=x onerror=alert(1)>`, `<svg onload=alert(1)>`. Attribute: `" onmouseover="alert(1)`, `' onfocus='alert(1)' autofocus='`.
- Script block: `'; alert(1); //` and `</script><script>alert(1)</script>`. URL: `javascript:alert(1)`, `&#106;avascript:alert(1)`, `data:text/html,<script>alert(1)</script>`.
- Sanitizer: malformed nesting (`<a><table><a>`), `<math>`, `<foreignObject>`, injected `id="location"`.
- Store each payload too, then view every page, mail, export and admin screen that shows the value.

## 4. Authentication and sessions (CWE-287, 307, 384, 521, 613)

Rules: AUTH-1 to AUTH-26, BRUTE-1 to BRUTE-3, SESS-1 to SESS-6, CRYPTO-5, CRYPTO-6

### Passwords and login limits
Forms
- Length check only (often 4 or 6), no breached or common password check.
- No attempt limit on login, reset, MFA or code verification.
- "No account with this email", or a different status or text for unknown user and wrong password.

Looks fixed, is not
- Composition regex (upper, digit, symbol) added: `Password1!` passes. AUTH-2 and AUTH-3 ask for the opposite.
- Same message, different timing: `user == null || !verify(..)` skips the hash for unknown users. Verify against a dummy hash. Registration and reset leak too.
- Count read, checked, then incremented: parallel requests all pass. Use an atomic increment-then-check. The same race breaks "max N sessions".
- Limit per IP only (rotating IPs) or per account only (spraying).
- Very long passwords accepted without a cap (hashing cost as DoS). The opposite also fails: a cap under 64 (AUTH-1) or silent truncation (bcrypt stops at 72 bytes).

### Sessions and cookies
Forms
- Token from a counter, timestamp, user ID, hash of those, or a non-crypto random.
- Session ID kept across login or privilege change (fixation).
- Session ID accepted from the URL or a request parameter.
- Cookie without `HttpOnly`, `Secure` or `SameSite`; `SameSite=None` without need.
- Access or refresh tokens, or user records, in `localStorage` or `sessionStorage`.

Looks fixed, is not
- Login sets `session.userId` with a framework session but never calls regenerate.
- `SameSite` (`Lax` or `Strict`) taken as full CSRF protection (SESS-4); with `Lax` a state-changing GET still goes through.
- `Domain=.example.com` sends the cookie to every subdomain; the `__Host-` prefix forbids it (SESS-3).
- Logout clears a cookie with a different path than it was set with.
- Logout only clears the cookie; the token still works.
- Password or role change leaves other sessions, refresh tokens and reset tokens alive, or the old role cached in the session or token.

Also check
- Sessions have both an idle and an absolute end, checked on the server.
- A risk signal (new IP or device) triggers re-authentication where SESS-9 asks for it.
- Changing email, password or MFA asks for the password or a factor again (AUTH-11).

### JWT
Forms
- `decode` without verify, or the payload base64-decoded by hand and trusted.
- Algorithm taken from the token header, not set by the server; `none` in the allowed list.
- Secret short, a tutorial value, derived from app name or environment, or defaulting to `""`.
- No `exp`, or a lifetime of days or a year.
- Personal data, card data or password hash in the payload (signed, not encrypted).
- RS256 public key accepted as an HMAC secret; `jku`, `x5u` or `jwk` header followed (AUTH-21, AUTH-22).

Looks fixed, is not
- Signature verified, but the user ID or role is then read from the request body.
- `exp` present, but no revocation, so logout and password change do nothing.
- Verify without `iss` and `aud`.
- Same secret used for signing and encryption.
- Refresh token accepted as access token or the reverse: no type check, and `secret + "_refresh"` is not a separate secret (SEC-5).
- Logout takes `jti` from a decode that does not verify (AUTH-21).
- Revocation list written but not checked on every route. "Log out everywhere" or a password change leaves issued access tokens valid: keep a per-user "valid after" time (AUTH-24).

### MFA, reset, refresh, OAuth
Forms
- Reset token from `md5(user + time)`; no expiry; reusable; new password mailed.
- OAuth `state` missing, predictable, or not compared on callback.
- No PKCE or `plain` PKCE (AUTH-16); redirect URI matched by prefix or wildcard (AUTH-17).
- Refresh token never rotates, never expires or is stored as is.

Looks fixed, is not
- Password step of MFA returns a session that already works on normal routes; MFA code endpoint has no attempt limit; TOTP code accepted twice.
- Reset token marked used after a separate check (two requests race); older tokens stay valid after a new request or a password change; stored unhashed.
- New password on reset skips the breached-password check (AUTH-3).
- Rotation without reuse detection: a replayed old refresh token should revoke the whole session's tokens. Check and mark-used not atomic. Each rotation restarts the lifetime, so there is no absolute expiry (AUTH-19). A reuse grace window hands the new tokens to whoever replays the old one.
- `state` checked for existence only: not bound to the user's session, no expiry, or not deleted after use. OIDC: `nonce` and `aud` of the ID token not checked.

Grep and look at
- `jwt\.decode\s*\(`; `jwt\.verify\s*\([^,]+,[^,]+\s*\)` (no options); `algorithms` containing `none`
- `jwt.sign(` without `expiresIn` or `exp`; `SECRET.*=.*["']`
- `(localStorage|sessionStorage)\.setItem.*token`; `sameSite.*None`; cookie setters without `httpOnly`
- `session.userId =` with no `regenerate`; `password.*==`
- Test locally: `alg: none` with empty signature, edited `role`, expired token, preset session ID, reused reset link and `state`, parallel wrong logins, rate-limit bypass by changing IP or client IP headers.

Correct: a maintained auth library or provider. Random opaque session token (the store may keep its hash), rotated on login, ended server side. Verify JWTs with a fixed algorithm, issuer and audience.

## 5. Cryptography (CWE-326, 327, 328, 330, 759, 916)

Rules: CRYPTO-1 to CRYPTO-10, AUTH-5, AUTH-6, SEC-5

Forms
- Passwords stored with MD5, SHA-1 or SHA-256, salted or not; reversible encryption or Base64 instead of a hash.
- AES in ECB mode (equal blocks show through), DES, or CBC or CTR with no MAC (bits can be flipped to change `"admin":false`).
- IV or nonce that is zero, constant, from a counter that restarts with the process, or truncated (4 random bytes).
- `Math.random()`, `random.randint`, a time seed or a hash of user data used for tokens, keys, codes, session IDs or temporary passwords.
- Key is the password itself (truncated or padded), or one fast hash of it; static or short salt; low PBKDF2 count.
- `hash(secret + message)` as a MAC (length extension). Use HMAC.
- Home-made cipher, hash, random generator or "obfuscation" (XOR, shifting characters, Base64) presented as protection.
- Encryption key in code or config, logged when generated, kept in the same table as the ciphertext, or in browser storage.

Looks fixed, is not
- GCM, but the nonce repeats under one key, or plaintext is used before the tag check passes. Random 96-bit nonces are safe only up to about 2^32 messages per key: check that the key rotates.
- CBC with a MAC that does not cover the IV, is checked after decryption, or is compared with `==`.
- "Bad padding" and "bad MAC" give different errors, statuses or timing (padding oracle).
- Right algorithm, weak parameters (bcrypt at a low cost, PBKDF2 at 1,000 or 100,000 rounds): compare with AUTH-5.
- One key for encryption and signing, or for all tenants. Derive per purpose and tenant (HKDF with distinct `info`).
- Constant-time compare written by hand, or skipped for API keys, webhook signatures and reset tokens.
- Key rotation "supported" but ciphertext carries no key version.

Grep and look at
- `md5\s*\(`, `sha1\s*\(`, `SHA1`, `DES`, `RC4`, `ECB`, `mode_ECB`, `createCipher\b`
- `iv\s*=\s*\[0`, `IV\s*=\s*["']0`, `static.*[Ii][Vv]`, `Math\.random`, `randint\(`, `random\.seed`
- `iterations.*\b\d{1,5}\b`, `rounds\s*=\s*\d\b`, `key\s*=\s*password`, `AES\s*\(\s*password`
- `(signature|mac|token|hash)\s*(==|!=|===|!==)`
- `random\.random`, `rand\(\)`. Test: encrypting the same plaintext twice must give different ciphertext.
- SHA-1 is legitimate in a k-anonymity breached-password lookup (only a hash prefix is sent). Judge the use, not the hit.

Correct: a vetted library's authenticated encryption with a fresh nonce per message, its password hash, HMAC, its CSPRNG and its constant-time compare. Keys from KMS or vault; for data at scale, envelope encryption.

Do not report a hit without reading the call: a fast hash for file checksums or cache keys is fine, the same hash for passwords or signatures is not.

## 6. Input validation (CWE-20, 180, 1284, 1321, 1333)

Rules: P-3, API-1, API-2, DOS-1 to DOS-3, INJ-7, INJ-8, INJ-14, LOGIC-4

Forms
- Validation only in the browser; the handler stores `request.body` values as they come.
- No type check: an array, object or boolean where a string is expected (`{"$gt":""}`, `["a@b.c"]`).
- Numbers: negative quantity or amount, `NaN`, `Infinity`, float where integer is meant, discount over 100.
- No maximum on string length, array or batch size, field count, JSON depth, body size.
- Regex with nested or overlapping quantifiers (`(a+)+`, `([a-zA-Z0-9]+)*@`, `(/.*)*`), or a pattern supplied by the user.
- URL input not parsed: scheme, host and embedded credentials unchecked.
- `pickle.loads` or similar on request data; XML parser with DTDs or entities on; outside API responses stored unchecked.
- User input as object key or array index (`config[key]`, `items[i]`): `__proto__`, `constructor`, negative or huge index.

Looks fixed, is not
- Regex without `^` and `$` (or full-match call): `../../etc/passwd` "matches" `[a-z]+`.
- Length checked after the regex instead of before it.
- Checked, then decoded, normalized, lowercased or path-resolved. Canonicalize first: null bytes (`x.php\x00.jpg`), `%252e`, Unicode forms, look-alike letters in names (`аdmin` with a Cyrillic a).
- Each factor in range, product overflows the integer type or passes the business limit.
- `parseInt("10abc")` returns 10; `Number("")` returns 0. Match the whole string first.
- Loose comparison (`==`; PHP treats `"0e1..." == "0e2..."` as true).
- One endpoint validates; the import, OAuth sign-up, admin or internal path to the same data does not.
- Testing a user-supplied pattern against a blocklist of "bad regex shapes". Escape the input, or use a linear-time engine (RE2).

Grep and look at
- `req(uest)?\.(body|params|query)\.\w+` flowing to storage or queries with no schema in between
- `parseInt\(`, `Number\(`, `parseFloat\(` without a NaN and range check; `new RegExp\(` on input
- `pickle\.loads`, `yaml\.load\(`, `unserialize\(`, XML parser setup
- Test: null, empty, max+1, min-1, 2^31, 2^32, 2^64, wrong types, `%00`, `%2500`, `%2E%2e%2F`, overlong UTF-8, `\ufeff`, and `aaaa...!` (30 or more) against each regex.

Correct: a server-side schema per endpoint (type, length, range, format, unknown fields rejected), shared by every path that writes the same data.

Also check
- Missing values: code that reads `user.profile.address.city` from partial input or API data fails with a stack trace or half-done work (FAIL-4).
- Binary uploads handled as text: decode errors corrupt data, and string or regex checks on bytes prove nothing. Compare bytes and use a parser for the format.
- Validation done on formatted or encoded output instead of the raw input.

## 7. Configuration and deployment (CWE-16, 209, 215, 346, 1392)

Rules: CONF-1 to CONF-8, API-3, API-4, HDR-1 to HDR-7, FAIL-5, SEC-3, OPS-1

Forms
- `DEBUG = true` as a constant; debug, test or profiler routes registered (`/debug/env`, `/__debug__`); dev tools or dev dependencies in the production build.
- `error.stack`, exception text or SQL errors in responses.
- Seeded admin account, default password, empty database or cache password, placeholder secret (`changeme`, `test123`) that the app accepts in production.
- CORS `*` with credentials, or the request `Origin` echoed back.
- Security headers missing, all or some (CSP, HSTS, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, `frame-ancestors`); no `Cache-Control: no-store` on sensitive responses (DATA-4).
- Admin panel public, on a default path, with only the ordinary user login: no MFA, no recent re-authentication, no audit log.
- Debugger (9229), profiler, metrics, database, cache or search ports listening on public interfaces, often without authentication.

Looks fixed, is not
- Debug flag read from env but defaulting to development when unset.
- CORS regex unanchored or loose: `.*example\.com$` matches `evil-example.com`; `example\.com` matches `example.com.evil.net`. Compare whole origins; for subdomains parse the host and require `.example.com` as suffix.
- `null` origin allowed. `localhost` or `http:` origins left in the production list. `Vary: Origin` missing.
- Debug routes hidden from the UI or blocked by a list, but still registered.
- Stack traces off in one handler; the framework default handler still prints them.
- Generic message that still differs by which part failed.
- Admin protected only by a secret path or by the frontend router.
- Headers copied from old snippets: `X-XSS-Protection` set (HDR-7 says no), CSP without `object-src`, `base-uri` or `frame-ancestors` (HDR-1).

Grep and look at
- `DEBUG\s*=\s*(true|True|1)`, `NODE_ENV`, `APP_ENV` defaults, `--inspect`
- `error\.stack`, `err\.message` in a response, `traceback`
- `Access-Control-Allow-Origin`, `origin:\s*(\*|true)`, `credentials:\s*true`
- `listen(` , `0.0.0.0`, `ports:` in compose and manifests

Correct: production is the default mode; dev routes are not registered there; one error handler returns a reference ID; exact origin allowlist; the app refuses to start with a missing or placeholder secret. `*` on public, read-only data without credentials is not a finding (API-4).

### Log injection (CWE-117)
Rules: INJ-10, LOG-3, LOG-4
- Forms: input concatenated into log lines, so CR or LF forges entries; whole request, header or user objects logged.
- Looks fixed, is not: newlines stripped in one logger while direct `print` or `console.log` calls remain.
- Correct: structured logging, CR, LF and delimiters stripped from values, no secrets or full personal data (LOG-3).

## 8. Dependencies and supply chain (CWE-353, 1104, 1357)

Rules: OP-7, SUP-1 to SUP-7, CTR-1

Forms
- Invented package name (slopsquatting) or look-alike (`lodashs`, `requets`, `cripto`, `1odash`, swapped or doubled letters).
- `*`, `latest`, empty or wide ranges; no committed lockfile.
- Outdated, deprecated or end-of-life versions; no vulnerability scan in CI.
- A large or unmaintained library for something the platform does.
- CDN `<script>` without Subresource Integrity (needs `crossorigin` too); downloaded tool or script executed without a pinned hash.
- Registry reached over HTTP or with certificate checks off.

Looks fixed, is not
- Package exists on the registry: that alone does not make it safe. Check publisher, age, repository, downloads, install scripts and a far more popular near-identical name.
- Lockfile committed, but CI runs `npm install` instead of `npm ci` (or the ecosystem's locked install).
- Exact direct versions, unreviewed transitive ones (install scripts, unexpected native code or network calls). Compromises have arrived that way (event-stream).
- Scan runs on direct or production dependencies only, or cannot fail the build.
- Vendored copy that nobody updates.

Grep and look at
- `"\*"`, `"latest"`, `"[\^~]` in `package.json`; unpinned lines in `requirements.txt`; `postinstall`, `preinstall`
- `<script src="http` without `integrity=`; `curl ... | sh`
- Lockfile diff for packages nobody asked for. Run the ecosystem's audit command.

Correct: verify the exact name before install, commit the lockfile, install frozen, scan the whole tree on every build, keep an SBOM (SUP-4).

## 9. API security (CWE-200, 209, 639, 770, 862, 915)

Rules: AUTHZ-1 to AUTHZ-7, API-1 to API-3, BRUTE-1, BRUTE-8, DATA-2, FAIL-5

Forms
- Route with no authentication, such as an internal, debug or admin route.
- Object looked up by ID from the request with no owner or tenant check: read, update or delete another user's record.
- Whole request body assigned to a model (`user.update(request.body)`, field loop, spread): attacker sets `role`, `balance`.
- Whole database record returned (password hash, MFA secret, contact data), also through joined relations (supplier cost) or debug fields (SQL text, server ID, timing).
- Price or total taken from the request instead of computed on the server (PAY-1).
- No rate limit on routes that send SMS or mail, or cost money.
- Errors that show internals, or tell "not found" from "not yours".

Looks fixed, is not
- Login checked, ownership not. Ownership checked on GET but not on PUT, DELETE, export, batch or nested routes (`/orders/{id}/items`).
- UUIDs instead of a check.
- Rate limit per IP only on login or code sending: also count per account, phone number or address; queue or cap expensive jobs; answer `429` with `Retry-After` (BRUTE-8).
- Owner or tenant ID taken from the request body or URL instead of the session.
- The main object is checked but IDs inside the body (source account, address) are not.
- Allowlist on top level only: nested objects pass (`payment.amount`). Blocklist of fields misses new ones.
- Fields hidden in the UI but present in the response.

Grep and look at
- `find(ById|One)?\(.*(params|body|query)`, `WHERE id =` with no user or tenant condition
- `update(req`, `create(req`, `\.\.\.req\.body`, `Object\.assign\(.*req\.body`
- `SELECT \*`, `return user`, `toJSON`; route list compared with auth middleware
- Test with two users: swap IDs on every verb.

Correct: deny by default in one middleware, query scoped by owner from the session, explicit input and output field lists per action.

Also check
- Limits exist on page size, batch size, array length and body size, not only on request rate.
- Old API versions, debug and internal routes are still reachable and skip newer checks.
- Authorization runs per object in batch, search, export and GraphQL resolver paths, not only on the single-item route.
- Third-party API and webhook data is verified and validated like user input; a webhook's signature is checked on the raw body.

## 10. File handling (CWE-22, 59, 377, 434, 732)

Rules: FILE-1 to FILE-7, INJ-9, DOS-2

Forms
- User file name or path joined to a directory and read, written or deleted (`../`, `..%2F`, absolute path).
- Stored file served or downloaded with no ownership check (FILE-7).
- Upload saved under the client's name, in the web root, with no extension, content or size check.
- Temp file with a predictable name (app name plus user ID), shared directory, default permissions, not removed on the error path (no `finally`).
- World-readable secrets, world-writable files or directories, executable uploads.

Looks fixed, is not
- `../` stripped once (`....//` survives), or checked before URL decoding or path resolution.
- `resolved.startsWith(base)` without a trailing separator: `/data/uploads-evil` passes `/data/uploads`.
- Path resolved but symlinks not followed (`resolve` versus `realpath`).
- Check, then open (TOCTOU): the file is swapped for a symlink in between. Open with no-follow and check the open handle.
- Extension only (renamed executable) or `Content-Type` only (client sets it). Magic bytes alone pass polyglots; re-encode images. Allowed containers still carry active content (PDF scripts or embedded files, Office macros).
- Size checked only from `Content-Length`, or after the whole file is in memory. No image pixel limit (FILE-2).
- Original name put into `Content-Disposition` unsanitized.
- `basename` used, but `.`, `..` or an empty result not rejected.
- Null byte or double extension (`shell.php.jpg`), case tricks, `.svg` or `.html` uploads served inline.
- `exists()` check and then create for temp files. Use `mkstemp` or exclusive create with mode `0600`.
- Permissions set after writing, or not verified when a key file is read.

Grep and look at
- `path\.join\(.*(req|params|filename)`, `open\(.*\+`, `sendFile\(`, `originalname`, `file\.name`
- `mktemp\(`, `"/tmp/" +`, `chmod.*(777|666)`, `umask`
- Archive extraction (`extractall`, unzip loops) without entry path and size checks

Correct: a database ID mapped to a server-side path, or server-generated names outside the web root; canonical real path contained in the base directory; allowlisted type checked by content.

## How to report a hit

Confirm the path from an input to the sink before reporting. Give the file and line, the form above that matched, the rule ID, and a local proof where OP-5 allows one. A grep hit alone is not a finding, and a clean grep is not a pass: missing checks (ownership, rate limit, validation) have no string to search for, so walk the routes.
