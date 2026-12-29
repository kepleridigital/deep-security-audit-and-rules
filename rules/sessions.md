# Sessions and cookies (SESS) [H]

Applies when: users stay logged in on any client (browser, mobile app, command line), by cookie, server session or opaque token.
Look for: `Set-Cookie`, cookie options (`httpOnly`, `sameSite`, `secure`), session libraries, CSRF libraries, logout handlers.
Skip when: nobody logs in. Without cookies only SESS-3 and SESS-4 are n/a; the rest still applies.

- SESS-1 Session tokens: CSPRNG, 128 bits of entropy or more, verified by the backend on every request.
- SESS-2 Issue a new token on login and on re-authentication, and end the old one (blocks fixation).
- SESS-3 Cookies: `Secure`, `HttpOnly`, `__Host-` prefix (else `__Secure-`), `Path=/`, `SameSite=Lax` at least and `Strict` where no cross-site entry is needed.
- SESS-4 CSRF: every state-changing request carries an anti-forgery token or a required custom header, plus Origin checks. `SameSite` alone is not enough. No state change on GET.
- SESS-5 Timeouts follow documented risk. Defaults: idle 15 to 30 min (2 to 5 min for high value), absolute 12 to 24 h.
- SESS-6 Logout and expiry end the session on the server. Password or MFA change offers or forces ending all other sessions.
- SESS-7 Users can list and end their sessions. Admins can end any session.
- SESS-8 Tokens never appear in URLs, logs or error messages.
- SESS-9 A change of IP, device or client mid-session is a risk signal: step up or re-authenticate. Do not hard-bind sessions to IP (it breaks mobile users).

## Tests

token entropy; cookie attributes; new token after login; logout invalidates on the server; idle and absolute timeouts; state change without an anti-forgery token is rejected.

## Read more

- [V7 Session Management](../reference/asvs-5.0/en/0x16-V7-Session-Management.md)
- [V3 Web Frontend Security](../reference/asvs-5.0/en/0x12-V3-Web-Frontend-Security.md)
- [Session Management](../reference/cheatsheets/cheatsheets/Session_Management_Cheat_Sheet.md)
- [Cross-Site Request Forgery Prevention](../reference/cheatsheets/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.md)
- [Cookie Theft Mitigation](../reference/cheatsheets/cheatsheets/Cookie_Theft_Mitigation_Cheat_Sheet.md)
