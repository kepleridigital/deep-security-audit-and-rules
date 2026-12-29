# Method: how to audit or harden a project with this folder

This is the only audit method in this folder. It has two stops where you wait for the owner: after the plan (step 3) and after the report (step 6). `rules/core.md` holds the limits that apply at every step (OP-1 to OP-8).

## 1. Profile the project

The project is the folder you were working in when you were sent here. If that is not clear, ask which project is meant. Read the project, not this folder. Do not open `.env` or other secret files; note only that they exist (OP-6).

Find out and write down, each with the file that shows it:

- Kind: web app, API, mobile app, desktop app, script or command-line tool, service, library, smart contract. A project can be several.
- Stack: languages, frameworks, package manager, database, hosting.
- Entry points:

| Type | Examples |
|---|---|
| HTTP routes | REST, GraphQL, RPC, server actions |
| Real-time channels | WebSocket, server-sent events |
| Webhooks | payment provider, source host |
| Admin and debug endpoints | `/admin`, `/debug`, `/graphql`, `/metrics` |
| File upload and download | `/upload`, `/files/:id` |
| Background work | queues, cron, workers |
| Outbound requests | calls to other services, URL fetchers |
| Local interfaces | command-line arguments, files opened, sockets, D-Bus, URL schemes |

- Who uses it: anonymous visitors, logged-in users, roles, tenants, admins, other services, AI agents.
- What is worth attacking: credentials and tokens, personal data, money and balances, keys, the ability to run code.
- Where secrets come from: environment, vault, CI settings, client-side build variables.
- External services: auth provider, payments, mail, AI, storage, chain nodes.
- Build and deploy: CI files, containers, hosting config.
- Risk level: normal, or high (`[L3]`: money, health, identity, admin of other people's data). If you cannot tell from the project, ask the owner in the plan.

## 2. Select what applies

Open `INDEX.md`. For each row, compare "Applies when" and "Look for" with the profile. Search the project for the listed names when the profile does not settle it. Put every row in exactly one list:

- **Applies**: you found evidence. Note the evidence (file, package, route).
- **Applies in part**: the "Skip when" case holds but names rules that still apply ("then only CRYPTO-5 and CRYPTO-7"). Note the file and those IDs.
- **Skipped**: the "Skip when" case holds and names no remaining rules, or you searched and found nothing. Note the reason in a few words.
- **Unsure**: say what you would need to know. A row the owner does not settle counts as "Applies".

Then load the rule files in the first two lists, plus `rules/core.md`. Load an Unsure file too once it counts as Applies. Inside a file that applies, single rules can still be n/a.

Several files often apply to one feature (an AI agent needs both `ai.md` and `agents.md`; a local service needs `desktop-local.md` and maybe `api.md`). Load all that match.

If the project has a feature that no row covers, do not stretch a rule to fit. List it under "Not covered by this folder".

Pick scanners from `checks/scanners.md` the same way: only those whose "When" matches, and say for each whether it is installed.

## 3. Plan, then stop

Show the owner this, and nothing else yet:

```
Project: <name>, <kind>, <stack>. Risk level: normal | high (why).

Applies
- <rule file> (<IDs>): <evidence found>
Applies in part
- `rules/<file>.md`, only <IDs>: <why the rest is skipped>
Skipped
- <rule file>: <reason>
Unsure
- <rule file>: <what is unclear>
Not covered by this folder
- <feature>: <why no rule file fits>

Questions for the owner (only what the project cannot answer)
- <for example: is the risk level high? is the source code meant to stay secret?>
- Required when live checks are proposed: which database, mail, payment and AI accounts does the local instance use, and are they all test accounts? (A local app often points at real services through its environment file, which you may not open.)

Scanners proposed
- <tool>: <what it finds here>. Installed: yes | no (install command)

Live checks proposed (only local targets, OP-5)
- <what you would start and probe, or "none: code review only">

Order of work: <rule files, most serious first>
```

Default order: AUTHZ, AUTH, INJ, PAY, SEC, SSRF, AI and AGENT, WEB3, then the rest by severity tag.

Wait for the owner's OK. The owner may strike or add items. Run nothing before that, except reading files. Run no live check until the owner has answered the question about the accounts behind the local instance.

If you cannot reach the owner (you are a subagent, or the run is unattended), return the plan as your result and end there. The same holds at the report stop in step 6.

## 4. Review

For each rule file in the plan, in order:

1. Orient. Mark the trust boundaries the file is about (browser to server, server to database, server to third party, user to user, program to other local programs). For a whole-project audit, apply STRIDE at each boundary (`rules/design.md`).
2. Check. Walk every rule in the file. Record pass, fail or n/a, each with evidence: file and line, config key, or probe result. A rule you could not check is "not checked", never "pass" (OP-4).
3. Attack, within OP-5. For each control found, try to break it: the inputs in `checks/attack-inputs.md`, ID swaps between two test users, role swaps, replayed requests, tampered tokens, concurrent requests, oversized input, a failed dependency. Prefer a local test over a live probe. Before the fixes are approved, write probes and tests only in a temporary directory outside the project; add nothing to the repository until step 7. Say in the report how findings combine (for example: a leaked ID plus a missing ownership check gives another user's data).
4. Run the approved scanners. Read their output yourself and confirm each result in the code before you report it. Redact secrets (OP-6).

When code was written by an AI tool, also go through the matching topic in `checks/ai-code-mistakes.md` (OP-8).

## 5. Severity

- Critical: account or system takeover, theft of money, access to all data, remote code execution. Fix at once.
- High: significant data exposure, unauthorized access for one role or tenant, financial loss with preconditions. Fix within days.
- Medium: weakens a defense or leaks limited information. Fix within weeks.
- Low: hardening gap with no direct exploit. Fix in normal maintenance.

Start from the tag in the rule file's title. Raise or lower by real exploitability and impact in this project, and say why.

## 6. Report, then stop

Summary first: scope, what was not checked and why, count by severity, top three risks.

Then one entry per finding:

```
ID: F-001
Rule: AUTHZ-3
Severity: Critical
Location: path/to/file:line (or config key, endpoint)
Evidence: what was observed; the request or steps that prove it
Impact: what an attacker gains
Fix: the concrete change
User-visible effect: none, or what changes for users (OP-2)
Verify: the test or probe that will prove the fix
```

A finding with no matching rule gets `Rule: none` and one line on why it still matters.

End with a coverage table: rule file, applies (yes, in part with the IDs, or no), rules passed, failed, not checked. Unverified items are listed as not checked, never as passed.

Wait for the owner's OK on which findings to fix (OP-1).

## 7. Fix

One finding at a time: write a failing test that reproduces it, fix it, see the test pass, attack again. A fix that fails the attack is not done. `checks/test-examples.md` shows the shape of such tests. A fix that changes what users see or can do needs its own approval (OP-2).

## Security tests the project should have

Each rule file with a "Tests" section says what the project's tests must prove. They run on every build, a failure blocks release, every security fix adds a regression test, and they use test fixtures only. In an audit, a missing test is a finding under P-9.

## Release gate

Do not ship with any open Critical or High finding, a failing security test, a secret in the repository or build, a dependency at CVSS 7.0 or higher without a documented exception, debug mode or source maps in the artifact, or missing rate limits on authentication and payment endpoints.

## Build mode

When you are asked to build a feature rather than to audit: do steps 1 and 2 for the feature only, load the rule files that apply, and follow them while writing (OP-3). No plan stop is needed unless a rule conflicts with the requested behavior.
