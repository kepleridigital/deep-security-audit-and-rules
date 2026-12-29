# deep-security-audit-and-rules

An agent skill: a security rule book and an audit method for AI coding agents. The agent profiles your project, picks the rule files that apply, shows you a plan, reviews the code, reports findings with rule IDs such as `AUTHZ-3`, and fixes only what you approve.

[`SKILL.md`](SKILL.md) is what the agent reads first. This file is for people.

## Install

Put this folder, under the name `deep-security-audit-and-rules`, in the skills folder of your agent. For many agents that is `~/.agents/skills/`; Claude Code uses `~/.claude/skills/`. For example:

```
git clone https://github.com/kepleridigital/deep-security-audit-and-rules ~/.agents/skills/deep-security-audit-and-rules
```

Then ask the agent, inside your project, to audit it.

It needs nothing else. The scripts in `tools/` are only for maintenance and need Python 3.

## What is inside

- `SKILL.md`: the entry point for the agent.
- `METHOD.md`: the audit method, with two stops where the agent waits for you (after the plan and after the report).
- `INDEX.md`: one row per rule file, saying when it applies.
- `rules/`: the rules, one small file per topic.
- `checks/`: attack inputs, scanner commands, common mistakes in AI-written code, test examples.
- `reference/`: text copies of the OWASP sources, each with its licence file.

## Licence

Creative Commons Attribution-ShareAlike 4.0, see [`LICENSE`](LICENSE). The copies in `reference/` keep their own licence files.

## Keeping it healthy

- Rule IDs are permanent. Add new numbers; never renumber or reuse one.
- Each rule file starts with "Applies when", "Look for" and "Skip when". `INDEX.md` is built from those lines: after changing a rule file run `python3 tools/index.py --write`, and `python3 tools/index.py --check` to test that the index and all local links are sound.
- The folder is a git repository. Commit after each change so that it can be undone.
- Facts in the rule files were checked on 2026-12-28 (rule book version 3.0.0, before the split into files; `web3.md` and `desktop-local.md` were written and checked the same day). Review them when a source below publishes a new version.

## Sources

OWASP ASVS 5.0.0 (May 2025). OWASP Cheat Sheet Series. OWASP Top 10:2025. OWASP API Security Top 10 2023. OWASP Top 10 for LLM Applications 2025. OWASP Top 10 for Agentic Applications 2026. OWASP MASVS 2.1. OWASP WSTG. NIST SP 800-63B and SP 800-57. NSA/CISA Kubernetes Hardening Guidance. The sources of `web3.md` and `desktop-local.md` are listed at the end of those files.

Local copies in `reference/` were taken in March 2026, text only; each keeps its licence file.

- ASVS: https://github.com/OWASP/ASVS
- API Security: https://github.com/OWASP/API-Security
- Cheat Sheet Series: https://github.com/OWASP/CheatSheetSeries
- AI code anti-patterns (the source of `checks/ai-code-mistakes.md`): https://github.com/Arcanum-Sec/sec-context

## Removed, with links to get it again

- OWASP Code Review Guide (the full guide is a PDF): https://github.com/OWASP/www-project-code-review-guide
- The PDF of ASVS 5.0 and the pictures of all guides: in the OWASP repositories above.
- The long versions of the AI code anti-patterns (breadth and depth): in the Sec-Context repository above.
- Old ASVS versions (1.0 to 4.0), the 2019 API Security edition, and all translations: in the OWASP repositories above.
- Trail of Bits skills for Claude Code: https://github.com/trailofbits/skills
- Tool source code that was once kept here. Install a tool when you need it; `checks/scanners.md` lists the ones an audit can use. Others: nuclei (https://github.com/projectdiscovery/nuclei), ZAP (https://github.com/zaproxy/zaproxy), DependencyCheck (https://github.com/dependency-check/DependencyCheck), codeql-action (https://github.com/github/codeql-action), DefectDojo (https://github.com/DefectDojo/django-DefectDojo), coreruleset (https://github.com/coreruleset/coreruleset), fail2ban (https://github.com/fail2ban/fail2ban), traefik (https://github.com/traefik/traefik), k6 (https://github.com/grafana/k6), locust (https://github.com/locustio/locust).
