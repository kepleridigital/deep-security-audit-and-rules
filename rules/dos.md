# Denial of service (DOS) [H]

Applies when: the project accepts requests over a network (it listens on a port or is hosted), or processes data that other people supplied (queue worker, scheduled job).
Look for: body-size and timeout settings, regular expressions applied to user input, search, export, image processing and AI endpoints, reverse proxy config.
Skip when: it only makes outbound calls and handles no data that other people supplied (a queue worker or scheduled job that processes user data still applies), or is a local-only program (then LOCAL-66 for parsing untrusted files).

- DOS-1 Timeouts on every query, outbound call and long computation.
- DOS-2 Limit body size, upload size, field count, nesting depth, concurrent connections per client, and memory per request.
- DOS-3 Regular expressions: no patterns from users, no catastrophic backtracking, bounded input length.
- DOS-4 Expensive operations (search, export, image processing, AI calls) get stricter limits or a queue.
- DOS-5 Slow-request protection: header and body timeouts, a buffering reverse proxy.
- DOS-6 SHOULD put a CDN or DDoS protection service in front of public apps.

## Read more

- [Denial of Service](../reference/cheatsheets/cheatsheets/Denial_of_Service_Cheat_Sheet.md)
- [unrestricted resource consumption](../reference/api-security-2023/en/0xa4-unrestricted-resource-consumption.md)
