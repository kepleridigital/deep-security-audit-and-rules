# Email and phishing (MAIL) [M]

Applies when: the project sends email or owns a domain.
Look for: `resend`, `sendgrid`, `postmark`, `nodemailer`, SES; mail templates; DNS records for the domain.
Skip when: sends no mail and owns no domain.

- MAIL-1 Publish SPF, DKIM and DMARC for every sending domain, with DMARC moved to `quarantine` or `reject`. Domains that send no mail get a rejecting policy too.
- MAIL-2 User input never reaches mail headers (INJ-10). Mail templates encode user data.
- MAIL-3 Links in mail use your own domain over HTTPS and carry only single-use, expiring tokens.
- MAIL-4 Show domain names in canonical form and flag lookalike (mixed-script) names in user-supplied links.
- MAIL-5 Prefer phishing-resistant login (AUTH-12) for admins and staff.
- MAIL-6 Never ask for a password or code by email. Say so in the product.
