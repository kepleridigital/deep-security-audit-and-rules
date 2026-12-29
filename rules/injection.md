# Injection and unsafe input (INJ) [C]

Applies when: the project takes input from outside and passes it to a database, shell, browser, template, parser, file path, header or redirect. In practice: nearly every project.
Look for: raw SQL (`$queryRaw`, `.query(`, string-built SQL); `exec`, `spawn`, `child_process`, `eval`, `new Function`; `innerHTML`, `dangerouslySetInnerHTML`, `v-html`; template engines; XML and YAML parsers; `redirect(`; CSV or spreadsheet export; deep merge helpers.
Skip when: rarely the whole file; mark single rules n/a (no XML: INJ-8, no LDAP: INJ-11).

- INJ-1 Database: parameterized queries or a safe query builder only. Never build queries by string concatenation, including raw-query escape hatches. Dynamic identifiers (column, sort order) come from an allowlist.
- INJ-2 Data read back from storage is still untrusted (second-order injection).
- INJ-3 Document databases: enforce scalar types. Reject query operators and server-side script clauses in input.
- INJ-4 OS commands: avoid. If needed, pass an argument array with no shell and allowlisted values. Never feed input to dynamic code evaluation.
- INJ-5 XSS: encode output per context (HTML body, attribute, script string, URL, CSS). Use the framework's auto-escaping. Never pass untrusted data to raw-HTML sinks. Rich text goes through a maintained allowlist sanitizer.
- INJ-6 Templates: never compile or render untrusted input as a template.
- INJ-7 Prototype or object pollution: no deep merge of untrusted objects. Block keys such as `__proto__`, `constructor`, `prototype`.
- INJ-8 XML: disable external entities and DTDs.
- INJ-9 Paths: build file paths from server-generated names. Reject `../`, absolute paths and their encoded forms.
- INJ-10 Headers and logs: strip CR and LF from any value placed in a header or log line.
- INJ-11 LDAP, XPath, mail commands: use parameterized or escaping APIs for that interpreter.
- INJ-12 Spreadsheet export: follow RFC 4180 quoting, and prefix a single quote to cells that start with `=`, `+`, `-`, `@`, tab or null.
- INJ-13 Redirects: only to allowlisted destinations.
- INJ-14 Deserialize untrusted data only with safe, data-only formats.

## Tests

SQL, document-database, command, template, header and path payloads change nothing; stored and reflected script payloads come out encoded.

## Read more

- [V1 Encoding and Sanitization](../reference/asvs-5.0/en/0x10-V1-Encoding-and-Sanitization.md)
- [V2 Validation and Business Logic](../reference/asvs-5.0/en/0x11-V2-Validation-and-Business-Logic.md)
- [Injection Prevention](../reference/cheatsheets/cheatsheets/Injection_Prevention_Cheat_Sheet.md)
- [SQL Injection Prevention](../reference/cheatsheets/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.md)
- [Query Parameterization](../reference/cheatsheets/cheatsheets/Query_Parameterization_Cheat_Sheet.md)
- [OS Command Injection Defense](../reference/cheatsheets/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.md)
- [Cross Site Scripting Prevention](../reference/cheatsheets/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.md)
- [Input Validation](../reference/cheatsheets/cheatsheets/Input_Validation_Cheat_Sheet.md)
- [Deserialization](../reference/cheatsheets/cheatsheets/Deserialization_Cheat_Sheet.md)
- [XML External Entity Prevention](../reference/cheatsheets/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.md)
