# Access control (AUTHZ) [C]

Applies when: the project has more than one user or role, or any record that belongs to a user or tenant.
Look for: role and permission checks, auth middleware, admin routes; queries by an ID taken from the request; `tenantId`, `orgId`, `ownerId`; database row-level security policies.
Skip when: single-user program with no remote access.

- AUTHZ-1 Enforce on the server, in one trusted layer, on every request. Hiding UI elements is not a control.
- AUTHZ-2 Function level: deny by default. Each route or action names the roles or permissions it needs. Every route is either authenticated or documented as public.
- AUTHZ-3 Object level: on every read, write and delete, check that this user may access this specific record. Random IDs help but never replace the check.
- AUTHZ-4 Field level: accept only an allowlist of writable fields per action (blocks mass assignment such as `role`, `price`, `owner`). Return only fields the caller may see. Never serialize whole records by default.
- AUTHZ-5 Changing the HTTP method, path casing, encoding or API version must not skip a check.
- AUTHZ-6 Admin functions have their own checks, separate from user functions.
- AUTHZ-7 Multi-tenant: every query carries the tenant filter, taken from the session and never from client input. Log cross-tenant attempts.
- AUTHZ-8 Keep a machine-readable authorization matrix (role x action) and generate tests from it. A broken test blocks release.
- AUTHZ-9 `[L3]` High-value actions need approval by a second person.

## Tests

matrix test for each role against each endpoint (allowed gives 2xx, otherwise 403 with no protected data); user A cannot read or change user B's objects; privileged fields in a request body are ignored; tenant A cannot reach tenant B.

## Read more

- [V8 Authorization](../reference/asvs-5.0/en/0x17-V8-Authorization.md)
- [Authorization](../reference/cheatsheets/cheatsheets/Authorization_Cheat_Sheet.md)
- [Access Control](../reference/cheatsheets/cheatsheets/Access_Control_Cheat_Sheet.md)
- [Insecure Direct Object Reference Prevention](../reference/cheatsheets/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.md)
- [Mass Assignment](../reference/cheatsheets/cheatsheets/Mass_Assignment_Cheat_Sheet.md)
- [Multi Tenant Security](../reference/cheatsheets/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.md)
- [broken object level authorization](../reference/api-security-2023/en/0xa1-broken-object-level-authorization.md)
- [broken object property level authorization](../reference/api-security-2023/en/0xa3-broken-object-property-level-authorization.md)
- [broken function level authorization](../reference/api-security-2023/en/0xa5-broken-function-level-authorization.md)
