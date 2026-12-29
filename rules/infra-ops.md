# Infrastructure and operations (OPS) [M]

Applies when: you operate the servers, network or production environment yourself.
Look for: Terraform or other infrastructure code, nginx or Caddy config, firewall rules, backup scripts, runbooks, deployment docs.
Skip when: fully managed hosting with no infrastructure of your own: then only OPS-6 to OPS-8.

- OPS-1 Segment the network: public edge, application and data tiers apart, with firewalls allowing only required ports. Admin access goes through an authenticated gateway.
- OPS-2 Zero trust: authenticate and authorize every request between services, whatever its network location.
- OPS-3 SHOULD run a web application firewall with a maintained rule set in anomaly-scoring mode, including bot detection. It supplements the code rules and never replaces them.
- OPS-4 Central log analysis with correlation rules and alerts. SHOULD add host and network intrusion detection and file integrity monitoring.
- OPS-5 SHOULD deploy deception: canary credentials, canary records and decoy endpoints that alert on any use. Rotate them quarterly.
- OPS-6 Backups: encrypted, access controlled, restore tested on a schedule.
- OPS-7 Cadence defaults. Every build: dependency scan, static analysis, secret scan, security tests. Weekly: review alerts. Monthly: update dependencies, review logs. Quarterly: vulnerability scan, access review. Yearly: penetration test, incident drill.
- OPS-8 Incident response plan with five phases: detect; contain (target 1 hour: isolate, preserve evidence, revoke sessions and credentials, block sources); eradicate (root cause, patch, remove persistence); recover (clean backups, verify integrity, notify as the law requires); review (post-mortem within a week, new detection rules and tests).

## Read more

- [Network Segmentation](../reference/cheatsheets/cheatsheets/Network_Segmentation_Cheat_Sheet.md)
- [Zero Trust Architecture](../reference/cheatsheets/cheatsheets/Zero_Trust_Architecture_Cheat_Sheet.md)
- [Virtual Patching](../reference/cheatsheets/cheatsheets/Virtual_Patching_Cheat_Sheet.md)
