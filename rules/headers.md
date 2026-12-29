# Browser security headers (HDR) [M]

Applies when: the project serves HTML to browsers.
Look for: `helmet`, `headers()` in `next.config`, middleware that sets headers, `vercel.json`, `_headers`, nginx or Caddy config.
Skip when: no HTML responses (pure JSON API: only HDR-2 and HDR-3; native app without web view: none).

- HDR-1 `Content-Security-Policy`: at least `default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'` (or `'self'`), scripts by nonce or hash. No `unsafe-inline` or `unsafe-eval`. SHOULD set a report endpoint and trial in report-only mode first.
- HDR-2 `Strict-Transport-Security`: `max-age` 1 year or more (2 years recommended) with `includeSubDomains`.
- HDR-3 `X-Content-Type-Options: nosniff`.
- HDR-4 `Referrer-Policy: strict-origin-when-cross-origin` or stricter.
- HDR-5 `Permissions-Policy` that denies unused features (camera, microphone, geolocation).
- HDR-6 `Cross-Origin-Opener-Policy: same-origin` on documents. `Cross-Origin-Resource-Policy: same-origin` on resources. `[L3]` Add `Cross-Origin-Embedder-Policy: require-corp`.
- HDR-7 Framing protection is `frame-ancestors`. `X-Frame-Options` is obsolete and may be added only as a fallback. Do not use `X-XSS-Protection`.
- HDR-8 Sensitive one-click actions (grant access, link account, pay, delete) need a confirmation step or re-authentication. This also covers click and tap hijacking through popups, which framing headers do not stop.

## Read more

- [V3 Web Frontend Security](../reference/asvs-5.0/en/0x12-V3-Web-Frontend-Security.md)
- [HTTP Headers](../reference/cheatsheets/cheatsheets/HTTP_Headers_Cheat_Sheet.md)
- [Content Security Policy](../reference/cheatsheets/cheatsheets/Content_Security_Policy_Cheat_Sheet.md)
- [HTTP Strict Transport Security](../reference/cheatsheets/cheatsheets/HTTP_Strict_Transport_Security_Cheat_Sheet.md)
- [Clickjacking Defense](../reference/cheatsheets/cheatsheets/Clickjacking_Defense_Cheat_Sheet.md)
