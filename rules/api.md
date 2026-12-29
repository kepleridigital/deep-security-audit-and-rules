# API, GraphQL, WebSocket (API) [H]

Applies when: the project exposes an HTTP API, GraphQL or WebSocket.
Look for: route handlers, OpenAPI files, `cors` settings, `graphql`, Apollo, Yoga, tRPC, `ws`, `socket.io`.
Skip when: no network interface.

- API-1 Every endpoint has a rate limit, max body size, max string and array length, and enforced server-side pagination.
- API-2 Validate requests against a schema. Reject unknown fields. SHOULD validate responses against a schema too.
- API-3 Keep an inventory of endpoints and versions. Retire old versions. No undocumented or debug endpoints in production.
- API-4 CORS: fixed origin or strict allowlist, `Vary: Origin`, never `null`, never `*` with credentials or sensitive data.
- API-5 GraphQL: limit depth, complexity or cost, and batch size and aliases. Disable introspection in production unless the API is public. Authorize in resolvers. SHOULD use persisted queries.
- API-6 WebSocket: TLS only, check Origin at handshake, authenticate at handshake, authorize each message, limit message size and rate.
- API-7 Third-party API data is untrusted input: validate it, set timeouts, do not follow its redirects blindly.

## Tests

rate limit returns 429 with `Retry-After`; GraphQL depth, cost, batch and introspection limits hold.

## Read more

- [V4 API and Web Service](../reference/asvs-5.0/en/0x13-V4-API-and-Web-Service.md)
- [REST Security](../reference/cheatsheets/cheatsheets/REST_Security_Cheat_Sheet.md)
- [GraphQL](../reference/cheatsheets/cheatsheets/GraphQL_Cheat_Sheet.md)
- [WebSocket Security](../reference/cheatsheets/cheatsheets/WebSocket_Security_Cheat_Sheet.md)
- [improper inventory management](../reference/api-security-2023/en/0xa9-improper-inventory-management.md)
- [unsafe consumption of apis](../reference/api-security-2023/en/0xaa-unsafe-consumption-of-apis.md)
