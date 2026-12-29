# Attack inputs and review hints

Inputs to try in the "attack" step (`METHOD.md` step 4), grouped by rule file, and things to look for that are easy to miss.

Limits (OP-5): only against a local instance or a test, with test accounts. Do not add inputs meant to destroy data (no `DROP`, no real payments). Some inputs here can still change data when the flaw exists: any SQL input in an `UPDATE` or `DELETE`, the time-delay ones included, can cut off the row condition and hit every row. So use SQL inputs only where you have read the query and it is a `SELECT`, or on a database you can throw away. For other write queries, prove the flaw by reading the code. Test update and delete routes for access control only on records made for the test. These are starting points: a filter that blocks them all proves little, so also read the code.

## Authentication (`rules/auth.md`)

Try:
- A protected endpoint with no credential, an expired token, a token with one changed character.
- A token with the algorithm set to `none`: `eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJzdWIiOiJhZG1pbiIsInJvbGUiOiJhZG1pbiJ9.`
- A token signed with HS256 using the server's public key as the secret (algorithm confusion).
- A changed `role`, user ID or tenant ID claim.
- An old refresh token after it was rotated; any token after logout or password change.
- A reset token twice, and after its expiry.
- Login and reset with a known and an unknown account: compare response text, status and timing.

Also look for:
- Development bypasses, optional auth middleware, routes added after the middleware was registered.
- The `kid` token header used to build a file path, a query or a URL.
- OAuth: `state` not bound to the session, login CSRF, codes or tokens in URL fragments, `Referer` headers or logs.

## Access control (`rules/access-control.md`)

Try, with two test users A and B:
- A's session on B's object ID, for every read, update and delete route.
- A normal user's session on each admin route; the same route with another HTTP method or path casing.
- Extra fields in an update body:
```json
{ "role": "admin", "isAdmin": true, "tenantId": "other-tenant", "ownerId": "other-user", "price": 0 }
```
- A list route with a huge page size (`?limit=999999`).

Also look for: a request body passed whole to the database layer; lookups by ID with no owner or tenant condition; admin checks that exist only in the user interface.

## Injection (`rules/injection.md`)

SQL (only on a `SELECT` you have read, or on a database you can throw away: see the limits at the top):
```
' OR '1'='1'--
') OR 1=1--
' UNION SELECT null,null,null--
'; SELECT pg_sleep(3)--          (Postgres)
'; SELECT SLEEP(3)--             (MySQL)
'; WAITFOR DELAY '0:0:3'--       (SQL Server)
```
Document databases:
```json
{ "$ne": null }
{ "$gt": "" }
{ "username": { "$regex": ".*" } }
{ "$where": "this.password.length > 0" }
```
OS commands:
```
"; id #
"| whoami #
"$(whoami)"
`id`
```
Templates (a result of 49 means the input was run as a template):
```
{{7*7}}   <%= 7*7 %>   #{7*7}   ${7*7}
```
Script in pages (the alert must not run, and the output must be encoded):
```html
"><img src=x onerror=alert(1)>
<svg onload=alert(1)>
<a href="javascript:alert(1)">x</a>
'-alert(1)-'
{{constructor.constructor('alert(1)')()}}
```
Object pollution:
```json
{ "__proto__": { "polluted": true } }
{ "constructor": { "prototype": { "polluted": true } } }
```
and in a query string: `__proto__[polluted]=true`

Paths:
```
../../../../etc/passwd
..%2f..%2f..%2fetc%2fpasswd
%252e%252e%252f
..\..\Windows\win.ini
```
Type confusion:
```json
{ "id": ["1", "2"] }
{ "amount": "999999999999999999999" }
{ "quantity": -1 }
{ "price": 0.0000001 }
```

Also look for: `postMessage` handlers that do not check the sender's origin; user input in `href` or `src`; error messages that echo input; `target="_blank"` links to user-supplied URLs without `rel="noopener"`; SVG uploads shown inline.

## Server-side request forgery (`rules/ssrf.md`)

Try as the URL, in a controlled environment only:
```
http://127.0.0.1/     http://localhost/     http://[::1]/     http://0.0.0.0/
http://169.254.169.254/latest/meta-data/                      (AWS and others)
http://metadata.google.internal/computeMetadata/v1/           (Google Cloud)
http://169.254.169.254/metadata/instance?api-version=2021-02-01   (Azure)
http://2130706433/    http://0x7f000001/                      (other forms of 127.0.0.1)
http://trusted.example@127.0.0.1/                             (userinfo trick)
```
and a public URL that answers with a 302 redirect to one of the above.

The metadata services want a header: Azure `Metadata: true`, Google Cloud `Metadata-Flavor: Google`, AWS IMDSv2 a token. So a refusal does not show that the server is safe: an error reply that comes from the metadata service still proves the server reached it.

## Sessions and browser boundary (`rules/sessions.md`, `rules/api.md`)

Try:
- A state-changing request with no anti-forgery token, and from another origin.
- These `Origin` headers on an API call, and read the CORS response headers:
```
Origin: https://evil.example
Origin: https://trusted.example.evil.example
Origin: null
```

## Files (`rules/files.md`)

Try: a script file renamed to an allowed extension; `photo.jpg.php`; an SVG with a script; a file over the size limit; an archive with an entry named `../../zipslip-probe-<random>.txt` (a name that cannot overwrite a real file; run it against a copy you can throw away and remove the probe file afterwards); a small archive that expands to gigabytes (only where a size check should stop it before extraction).

## API limits (`rules/api.md`, `rules/dos.md`, `rules/brute-force.md`)

Try: many quick requests to login, reset and code-verification routes (expect `429` with `Retry-After`); a very large body; deep nesting; for GraphQL a deeply nested query, many aliases of one field, a batch of queries, and an introspection query.

Also look for: regular expressions built from input; search and export routes with no limit.

## Webhooks and replay (`rules/replay.md`, `rules/payments.md`)

Try: a webhook with no signature, a wrong signature, an old timestamp, and the same event ID twice; the same idempotency key twice; a changed amount or a client-claimed "paid" status; two concurrent requests for the last unit of stock.

Also look for: the signature computed over parsed JSON instead of the raw body; a signature compared with `==`.

## Supply chain and CI (`rules/supply-chain.md`)

Look for:
- `pull_request_target` workflows that check out or run code from the pull request.
- Actions referenced by tag instead of commit hash; a workflow without a `permissions:` block.
- Untrusted text (`${{ github.event.* }}` titles, branch names) used inside a `run:` script.
- Caches shared between trusted and untrusted builds.
- `preinstall` and `postinstall` scripts in new dependencies.
- Private package names that could also be registered on the public registry (dependency confusion).
- Installs without a frozen lockfile (`npm install` instead of `npm ci`).

## Secrets and leakage (`rules/secrets.md`, `rules/config.md`)

Look for:
- Key-like values in client build variables (`NEXT_PUBLIC_`, `VITE_`, `EXPO_PUBLIC_`).
- Secret values passed to a logger or put into error text.
- Source maps, `.git/`, `.env` and backup files served by the web server.
- Stack traces, database errors, internal addresses and version banners in responses.

Web3 inputs are in the "Tests" section of `rules/web3.md`.
