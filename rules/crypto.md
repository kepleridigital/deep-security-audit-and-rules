# Cryptography (CRYPTO) [H]

Applies when: the project encrypts, hashes, signs, generates tokens or IDs that must be unguessable, or configures TLS.
Look for: `crypto.`, `createCipheriv`, `createHash`, `subtle.`, `Math.random`, `uuid`, libsodium, TLS and certificate settings, key files and key rotation code.
Skip when: no cryptography of its own beyond the platform defaults; then check only CRYPTO-5 and CRYPTO-7.

- CRYPTO-1 Symmetric: authenticated encryption only (AES-256-GCM or ChaCha20-Poly1305). Never ECB, unauthenticated CBC, DES, 3DES, RC4. If cipher and MAC are separate, encrypt then MAC.
- CRYPTO-2 Never reuse a nonce or IV with the same key. Store IV and tag with the ciphertext.
- CRYPTO-3 Hashing: SHA-256 or stronger. Never MD5 or SHA-1 for security. Passwords follow AUTH-5.
- CRYPTO-4 Every primitive gives at least 128 bits of security: RSA 3072 bits or more for new keys (2048 is the legacy floor), ECC on a 256-bit curve or larger (for example secp256r1, also called NIST P256). No PKCS#1 v1.5 padding.
- CRYPTO-5 Secrets, tokens, codes and IDs that must be unguessable come from a CSPRNG with 128 bits of entropy or more. General-purpose random functions, timestamps and UUIDs do not qualify.
- CRYPTO-6 Compare MACs, signatures and tokens in constant time. Errors must not reveal why decryption failed (padding oracle).
- CRYPTO-7 Transit: TLS 1.2 or 1.3 only, 1.3 preferred, for all external and internal traffic, with no fallback to plaintext. Strong suites only. `[L3]` Forward secrecy only.
- CRYPTO-8 At rest: field-level encryption for sensitive personal data, tokens and financial data, on top of disk encryption. Backups are encrypted.
- CRYPTO-9 Keys live in a vault, KMS or HSM, never in code, logs or beside the data. Rotation is documented (defaults: 90 days, 180 days for payment keys). Old keys still decrypt old data.
- CRYPTO-10 Design for algorithm agility: algorithm and key version are stored with the data.

## Tests

TLS versions; no IV reuse; old keys decrypt after rotation; sensitive fields are ciphertext in the database; comparisons use constant-time functions.

## Read more

- [V11 Cryptography](../reference/asvs-5.0/en/0x20-V11-Cryptography.md)
- [V12 Secure Communication](../reference/asvs-5.0/en/0x21-V12-Secure-Communication.md)
- [Cryptographic Storage](../reference/cheatsheets/cheatsheets/Cryptographic_Storage_Cheat_Sheet.md)
- [Key Management](../reference/cheatsheets/cheatsheets/Key_Management_Cheat_Sheet.md)
- [Transport Layer Security](../reference/cheatsheets/cheatsheets/Transport_Layer_Security_Cheat_Sheet.md)
