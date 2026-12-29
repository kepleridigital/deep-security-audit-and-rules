# Code and IP protection (OBF) [H]

Applies when: the project ships a closed-source product to clients (web bundle or mobile binary).
Look for: bundler and build config, source map settings, obfuscator config, release build settings.
Skip when: open-source projects, and projects with no client artifact. Ask the owner when unsure whether the code is meant to be secret.

Project doctrine: source code is a trade secret. These rules slow an attacker down. They never replace another rule in this file, and nothing sent to a client is ever secret.
- OBF-1 Production client bundles (web and mobile) are minified and obfuscated (control-flow flattening, string encoding, identifier renaming).
- OBF-2 No source maps, debug symbols, comments or development endpoints in production artifacts.
- OBF-3 Business logic, pricing rules, algorithms and keys stay on the server. The client receives results only.
- OBF-4 Repositories, build artifacts and backups are private and access controlled.
- OBF-5 Check each release artifact for leaked source, internal URLs and secrets.
- OBF-6 Obfuscation must not break CSP (no `unsafe-eval`) or integrity checks.
