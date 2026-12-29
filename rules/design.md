# Secure design (DESIGN) [M]

Applies when: a new feature is being designed, a trust boundary, data flow or dependency changes, or the audit covers a whole project (it is the method for the "orient" step in `METHOD.md` step 4).
Look for: design docs, architecture notes, existing threat models.
Skip when: the review is limited to one diff or one finding and the design did not change.

- DESIGN-1 Before building a feature, model its threats: list assets, mark trust boundaries, apply STRIDE (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) at each boundary, rank by likelihood and impact, design the controls, then verify them.
- DESIGN-2 Write the security requirements and the abuse cases next to the feature's requirements.
- DESIGN-3 Redo the threat model whenever a trust boundary, data flow or dependency changes.

## Read more

- [V15 Secure Coding and Architecture](../reference/asvs-5.0/en/0x24-V15-Secure-Coding-and-Architecture.md)
- [Threat Modeling](../reference/cheatsheets/cheatsheets/Threat_Modeling_Cheat_Sheet.md)
- [Secure Product Design](../reference/cheatsheets/cheatsheets/Secure_Product_Design_Cheat_Sheet.md)
- [Attack Surface Analysis](../reference/cheatsheets/cheatsheets/Attack_Surface_Analysis_Cheat_Sheet.md)
