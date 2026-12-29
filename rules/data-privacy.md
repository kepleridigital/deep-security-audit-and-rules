# Sensitive data and privacy (DATA) [H]

Applies when: the project stores or processes personal or sensitive data.
Look for: user tables with email, phone, address, ID or health fields; analytics and tracking SDKs; export features; what gets logged; `Cache-Control` on account pages.
Skip when: no data about people and nothing confidential.

- DATA-1 Classify data. Critical (passwords, keys, card data, tokens): never plaintext, never logged. High (email, phone, address, government ID, financial, health): encrypted at rest, masked in UI, access controlled. Medium (names, non-public profile): access controlled, not in URLs. Low: public.
- DATA-2 Collect and return the minimum. Select fields explicitly.
- DATA-3 No sensitive data in URLs or query strings.
- DATA-4 `Cache-Control: no-store` on sensitive responses. Clear client storage at logout (`Clear-Site-Data`).
- DATA-5 Mask by default in UI and exports (for example last 4 digits).
- DATA-6 Define retention periods and delete automatically. Support user export and deletion.
- DATA-7 No production personal data in development, tests or prompts.
- DATA-8 Hosts that process secrets: encrypt or disable swap, disable core dumps.

## Read more

- [V14 Data Protection](../reference/asvs-5.0/en/0x23-V14-Data-Protection.md)
- [User Privacy Protection](../reference/cheatsheets/cheatsheets/User_Privacy_Protection_Cheat_Sheet.md)
