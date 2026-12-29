# Native mobile apps (MOB) [H]

Applies when: the project ships a native mobile app. Maps to OWASP MASVS 2.1. The server-side rules apply to the app's backend unchanged.
Look for: `app.json`, `app.config.*`, `expo`, `react-native`, `ios/`, `android/`, `Info.plist`, `AndroidManifest.xml`, `*.xcodeproj`; `SecureStore`, Keychain, Keystore, `AsyncStorage`; deep link and URL scheme config.
Skip when: no native app (a responsive website is not one).

- MOB-1 Storage: secrets and tokens only in the platform's hardware-backed secure storage. Nothing sensitive in plain preferences, files, logs, backups, clipboard, screenshots or the app-switcher preview.
- MOB-2 Crypto: platform crypto APIs only. No hardcoded keys. Keys are generated and kept in the secure hardware where available.
- MOB-3 Auth: all authentication and authorization decisions on the server. Biometrics unlock a key held in secure storage and have a fallback. Re-authenticate for sensitive actions. Tokens are revocable per device.
- MOB-4 Network: TLS for everything. Never disable certificate validation. No cleartext exceptions. SHOULD pin certificates for your own endpoints, with a rotation plan.
- MOB-5 Platform: validate all deep links, intents and inter-app messages as untrusted input. Export only the components that need it. Request the minimum permissions.
- MOB-6 WebViews: load only trusted content. Disable script, file access and native bridges unless required.
- MOB-7 Code: enforce a minimum OS version and a way to force app updates. No vulnerable dependencies. Debugging off in release builds.
- MOB-8 Resilience: obfuscate the binary (OBF-1), detect tampering, rooted or jailbroken devices, debuggers and hooking, and respond by limiting function. The server still trusts nothing from the app.
- MOB-9 Privacy: collect the minimum, avoid persistent device identifiers, state what is collected, give the user control over their data.
- MOB-10 No API keys or secrets in the app binary. Calls to third-party services go through your backend.

## Tests

no secrets in the binary; nothing sensitive in plain storage or logs; invalid certificates are rejected; deep links with bad input are rejected.

## Read more

- [Mobile Application Security](../reference/cheatsheets/cheatsheets/Mobile_Application_Security_Cheat_Sheet.md)
- [Pinning](../reference/cheatsheets/cheatsheets/Pinning_Cheat_Sheet.md)
