# Autonomous agents (AGENT) [C]

Applies when: a model plans and calls tools. Maps to OWASP Agentic Top 10 2026 (ASI01 to ASI10).
Look for: tool or function definitions passed to a model, MCP servers and clients, agent loops, code-execution sandboxes, agent memory stores.
Skip when: the model only returns text and triggers no action (then `ai.md` is enough).

- AGENT-1 Goal hijack (ASI01): content the agent reads never changes its goal. Re-check planned actions against the user's original request.
- AGENT-2 Tool misuse (ASI02): each tool has a narrow scope, validated arguments, and limits on rate and cost. Destructive tools need approval.
- AGENT-3 Identity and privilege (ASI03): each agent has its own short-lived, least-privilege credentials. No inherited admin rights. Check authorization at every tool call for the user it acts for (blocks confused deputy).
- AGENT-4 Agentic supply chain (ASI04): allowlist, pin and review tools, plugins, tool servers and other agents. Tool descriptions are untrusted text.
- AGENT-5 Code execution (ASI05): generated code runs only in a sandbox with no secrets and with network and filesystem allowlists.
- AGENT-6 Memory and context poisoning (ASI06): validate what is written to memory, keep it per user and tenant, record its source, allow expiry and wipe.
- AGENT-7 Inter-agent communication (ASI07): authenticate and authorize messages between agents, protect their integrity, and treat them as untrusted input.
- AGENT-8 Cascading failures (ASI08): step limits, budgets, timeouts, circuit breakers and human checkpoints in long chains.
- AGENT-9 Human trust (ASI09): approval prompts show the exact action and its effect. The agent's own summary is not enough.
- AGENT-10 Rogue agents (ASI10): immutable logs of every tool call and decision, behavior monitoring and a kill switch.

## Read more

- [AI Agent Security](../reference/cheatsheets/cheatsheets/AI_Agent_Security_Cheat_Sheet.md)
- [MCP Security](../reference/cheatsheets/cheatsheets/MCP_Security_Cheat_Sheet.md)
