# Server-side request forgery (SSRF) [C]

Applies when: the server fetches a URL that input can influence (webhooks, link previews, imports, image proxies, PDF or screenshot rendering).
Look for: server-side `fetch`, `axios`, `got` or `request` with a variable URL; user-set webhook or callback URLs; headless browser rendering of user content.
Skip when: the server makes outbound requests only to fixed, hardcoded hosts.

- SSRF-1 Allowlist protocol (HTTPS), host, port and, where possible, path.
- SSRF-2 Resolve DNS, then block loopback, private, link-local and cloud metadata ranges (IPv4 and IPv6, including IPv4-mapped IPv6). Connect to the IP you checked (blocks DNS rebinding).
- SSRF-3 Do not follow redirects, or re-validate every hop.
- SSRF-4 Parse with one strict URL parser. Reject userinfo and hex, octal or decimal IP forms.
- SSRF-5 Enforce response size and time limits. Never return the raw response or internal error text.
- SSRF-6 SHOULD run fetchers in an isolated network segment with an egress allowlist.

## Tests

SSRF attempts to loopback, private and metadata addresses and through redirects are blocked.

## Read more

- [V1 Encoding and Sanitization](../reference/asvs-5.0/en/0x10-V1-Encoding-and-Sanitization.md)
- [Server Side Request Forgery Prevention](../reference/cheatsheets/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.md)
- [server side request forgery](../reference/api-security-2023/en/0xa7-server-side-request-forgery.md)
