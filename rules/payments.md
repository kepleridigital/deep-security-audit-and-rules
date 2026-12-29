# Payments and money (PAY) [C]

Applies when: the project takes money, or has balances, credits, coupons or limited stock.
Look for: `stripe`, `paddle`, `lemonsqueezy`, `paypal`, RevenueCat, in-app purchase code; `price`, `amount`, `checkout`, `refund`; payment webhooks.
Skip when: nothing of value is bought, sold, granted or counted.

- PAY-1 Never trust the client about payment status, amount or price. Confirm with the provider server to server before granting anything.
- PAY-2 Webhooks: verify the signature on the raw body in constant time, check timestamp age, deduplicate by event ID (REPLAY).
- PAY-3 Payment state is a state machine. Reject invalid transitions (a completed payment never becomes pending).
- PAY-4 Money is stored and computed in integer minor units or a decimal type. Never floating point.
- PAY-5 Idempotency key on every create, confirm, capture and refund.
- PAY-6 Limited resources (stock, seats, coupons, balance): atomic database operations or locks inside a transaction. Test with concurrent requests.
- PAY-7 Coupon and gift codes come from a CSPRNG, are rate limited and have use limits enforced on the server.
- PAY-8 Never store or log card data. Leave it to the provider's hosted fields.

## Tests

tampered amount or client-claimed success is rejected; a webhook with a bad signature, an old timestamp or a repeated event ID is rejected; the same idempotency key creates no second charge; concurrent requests cannot oversell or double-spend; money math uses integers.

## Read more

- [V2 Validation and Business Logic](../reference/asvs-5.0/en/0x11-V2-Validation-and-Business-Logic.md)
- [Third Party Payment Gateway Integration](../reference/cheatsheets/cheatsheets/Third_Party_Payment_Gateway_Integration.md)
- [Transaction Authorization](../reference/cheatsheets/cheatsheets/Transaction_Authorization_Cheat_Sheet.md)
- [unrestricted access to sensitive business flows](../reference/api-security-2023/en/0xa6-unrestricted-access-to-sensitive-business-flows.md)
