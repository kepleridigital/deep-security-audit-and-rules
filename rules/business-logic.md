# Business logic (LOGIC) [M]

Applies when: the project has multi-step flows, limits, quantities or counters.
Look for: checkout, booking, signup and onboarding steps; quotas; coupon and referral code; counters and balances.
Skip when: no state that a user could gain from by skipping, repeating or racing a step.

- LOGIC-1 Multi-step flows enforce their order on the server. No step can be skipped or repeated out of turn.
- LOGIC-2 Enforce business limits per user and globally on the server (quantity, amount, frequency).
- LOGIC-3 Check-then-act sequences are atomic (PAY-6). Test for race conditions.
- LOGIC-4 Reject negative, zero, overflow and out-of-range values where they make no sense.
- LOGIC-5 `[L3]` Require realistic human timing in sensitive flows.

## Read more

- [V2 Validation and Business Logic](../reference/asvs-5.0/en/0x11-V2-Validation-and-Business-Logic.md)
- [Abuse Case](../reference/cheatsheets/cheatsheets/Abuse_Case_Cheat_Sheet.md)
- [unrestricted access to sensitive business flows](../reference/api-security-2023/en/0xa6-unrestricted-access-to-sensitive-business-flows.md)
