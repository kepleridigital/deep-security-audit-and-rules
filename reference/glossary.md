# Glossary

Plain-language definitions for readers, taken unchanged from "Sentinel Protocol: General Security Documentation 2.0.0". Not rules, and not part of the fact check of the rule files.

| Term | Plain-Language Definition |
|------|--------------------------|
| **Anomaly scoring** | A WAF technique that adds up suspicious behaviors rather than blocking on a single rule match |
| **Authentication** | The process of proving who you are (login) |
| **Authorization** | The rules about what you are allowed to do after logging in |
| **BOLA/IDOR** | A flaw where you can access someone else's data by changing an ID number |
| **Brute force** | An automated attack that tries many password combinations rapidly |
| **CAPTCHA** | A test to distinguish humans from automated programs |
| **CORS** | Browser rules controlling which websites can talk to each other |
| **Credential stuffing** | Using stolen username/password pairs from other breaches to try to log in |
| **CSRF** | An attack that tricks your browser into performing unwanted actions |
| **CSP** | Browser instructions controlling which resources a page can load |
| **CSPRNG** | A source of random numbers secure enough for cryptographic use |
| **Defense in depth** | Using multiple independent security layers so no single failure is catastrophic |
| **DMARC** | Email authentication protocol that prevents domain spoofing |
| **Encryption at rest** | Protecting stored data by scrambling it |
| **Encryption in transit** | Protecting data while traveling over a network (HTTPS/TLS) |
| **FIDO2/WebAuthn** | Phishing-resistant hardware security key authentication standard |
| **Honeypot** | A fake system designed to attract and detect attackers |
| **Honeytoken** | Fake credentials or data that trigger alerts when accessed |
| **HSTS** | A header forcing browsers to always use HTTPS |
| **Idempotency** | Ensuring the same operation twice has the same effect as once |
| **JWT** | A compact token format for transmitting identity claims |
| **Kill chain** | The sequence of steps an attacker follows to achieve their objective |
| **LLM** | Large Language Model -- an AI system that processes and generates text |
| **MFA/2FA** | Requiring multiple forms of identity verification |
| **Microsegmentation** | Dividing a network into very small isolated zones |
| **OAuth/OIDC** | Standard protocols for third-party login (Google, Facebook) |
| **Password spraying** | Trying a few common passwords against many accounts |
| **Peppering** | Adding a secret value (stored separately) to passwords before hashing |
| **PKCE** | Security enhancement for OAuth preventing login flow interception |
| **Prompt injection** | Tricking an AI into ignoring its instructions and following attacker commands |
| **Proof of work** | A computational puzzle that makes mass automated requests expensive |
| **Rate limiting** | Restricting how many requests a user can make in a time period |
| **SBOM** | A complete list of all software components used in an application |
| **Session** | A temporary record remembering you are logged in |
| **SIEM** | System that aggregates and correlates security logs from all sources |
| **Slopsquatting** | Registering fake package names that AI tools hallucinate |
| **SSRF** | An attack tricking the server into making requests to unintended locations |
| **TLS** | The encryption protocol that makes HTTPS secure |
| **TOCTOU** | A race condition between checking and acting on a condition |
| **WAF** | Web Application Firewall -- inspects HTTP traffic for attacks |
| **Webhook** | An automated message between systems when an event occurs |
| **XSS** | An attack injecting malicious scripts into web pages |
| **Zero Trust** | Security model that verifies every request regardless of network location |
