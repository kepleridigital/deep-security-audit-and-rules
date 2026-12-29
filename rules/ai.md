# AI and LLM features (AI) [C]

Applies when: the project calls a language model.
Look for: `openai`, `@anthropic-ai/sdk`, `ai` (Vercel AI SDK), `langchain`, `llamaindex`, `ollama`; prompt files; embeddings and vector databases.
Skip when: no model call at run time (AI used only to write the code: see `checks/ai-code-mistakes.md`).

- AI-1 All model input other than the system prompt is untrusted: user text, documents, web pages, tool results, memory. No filter stops prompt injection reliably, so design for a hijacked model.
- AI-2 The model holds no authority. It gets the calling user's permissions at most, enforced outside the model by normal access control.
- AI-3 Model output is untrusted input. Validate and encode it before it reaches a browser, query, shell, file path or another system (INJ rules).
- AI-4 Consequential actions (send, pay, delete, change permissions, publish) need human approval or a strict allowlist of reviewed actions.
- AI-5 No secrets, keys or sensitive rules in prompts. Assume the system prompt will leak.
- AI-6 Separate instructions from data with clear structure. SHOULD filter input and output for injection patterns, personal data and secrets, and plant canary strings to detect leaks.
- AI-7 Retrieval (RAG): enforce per-user access control at query time. Sanitize documents before indexing. Keep tenants apart.
- AI-8 Limit use per user and session: requests, tokens, cost, loop steps. Alert on unusual use.
- AI-9 Log prompts, outputs and actions for audit, with secrets and personal data redacted.
- AI-10 Model and data supply chain: use trusted sources, verify integrity, pin versions, validate fine-tuning data.
- AI-11 Label AI-generated content. For critical output, require sources or a verification step.

## Tests

injection attempts cannot trigger unapproved actions or return another user's data; output is encoded before rendering; rate and cost limits hold; tools cannot reach outside their sandbox.

## Read more

- [LLM Prompt Injection Prevention](../reference/cheatsheets/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.md)
- [Secure AI Model Ops](../reference/cheatsheets/cheatsheets/Secure_AI_Model_Ops_Cheat_Sheet.md)
