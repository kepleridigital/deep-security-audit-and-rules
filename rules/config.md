# Configuration and information leakage (CONF) [M]

Applies when: the project runs as a server, hosted site or hosted backend.
Look for: `NODE_ENV` and debug flags, source map settings, Dockerfiles and server config, storage bucket policies, `/docs`, `/metrics`, `/health`, `/debug` routes.
Skip when: library, local script, desktop or command-line program (LOCAL covers those); CONF-1 and CONF-2 still apply to any release build.

- CONF-1 Debug mode off in production. No stack traces, queries, internal paths or version banners in responses.
- CONF-2 Remove sample code, default pages, unused HTTP methods (`TRACE`), unused features and unused ports.
- CONF-3 No source control metadata, environment files, backups or directory listings reachable.
- CONF-4 Change all default credentials. Databases and admin tools are not reachable from the internet.
- CONF-5 Cloud storage is private by default.
- CONF-6 API docs, metrics and health details are exposed only when intended, and then authenticated.
- CONF-7 Hardening is automated and identical across environments.
- CONF-8 Outbound connections go only to an allowlist of external systems.

## Tests

all headers present; `TRACE` disabled; environment files and source control metadata not served; CORS rejects unknown origins; the app refuses to start without required secrets; no critical or high dependency vulnerabilities.

## Read more

- [V13 Configuration](../reference/asvs-5.0/en/0x22-V13-Configuration.md)
- [Error Handling](../reference/cheatsheets/cheatsheets/Error_Handling_Cheat_Sheet.md)
- [security misconfiguration](../reference/api-security-2023/en/0xa8-security-misconfiguration.md)
