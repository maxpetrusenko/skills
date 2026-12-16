---
name: llm-api-procurement
description: Use when Max needs an API key or cheap/free LLM tokens.
---

# LLM API Procurement (cheap / free hosted model access)

Goal: find the cheapest or free way to get API access to a specific hosted LLM model, including free quotas, discounts, and new-user bonuses. Deliver a ranked recommendation with concrete numbers, not just links.

## Workflow

1. Identify the exact model ID/name first (e.g. `qwen3.8-max`). When unsure, confirm via provider listings.
2. Query public model-list endpoints for LIVE pricing — no auth needed:
   - OpenRouter: `curl -s https://openrouter.ai/api/v1/models` then filter with python json (fields: pricing.prompt/completion, context_length, architecture.modality, top_provider). Also the per-model endpoint `/api/v1/models/<author>/<slug>` returns detail.
   - Novita: `curl -s https://api.novita.ai/v3/openai/models` — public without auth; prices per M tokens.
   - Together / Fireworks / Groq / DeepInfra: listing endpoints need auth (401). Don't burn time; use their docs or skip.
3. Check the OFFICIAL provider for the model family (Qwen → Alibaba Cloud Model Studio / DashScope). Official host usually has the best free quota and can be cheaper than resellers:
   - CN billing table (curl-parseable, has per-model input/output prices + 免费额度 free quota + validity): https://help.aliyun.com/zh/model-studio/billing-for-model-studio
   - EN billing: https://www.alibabacloud.com/help/en/model-studio/billing-for-model-studio — often STALE for brand-new models; cross-check CN.
   - Models + base URLs + regions: https://help.aliyun.com/zh/model-studio/models (or EN /models)
4. Hunt for free quota / promos: grep docs for 免费额度 / "free quota" / "1 million tokens" / "90 days" / "Free Trial" / "token plan". Alibaba typically grants 1M free tokens per model for 90 days on new accounts, plus an AI Token Plan (~$6/mo) and AI Savings Plan promos (up to 47%).
5. Compare resellers and FLAG ripoffs (Novita listed qwen3.8-max at 10x OpenRouter's price).
6. Recommend: free-token path first (official provider), then cheapest paid (often OpenRouter at $2-3/M input tier).

## Pitfalls

- Search engines (Bing, DuckDuckGo) hit Cloudflare / human-verification challenges in the headless browser — skip them for this research; go straight to provider endpoints and official docs.
- Do NOT default to the Tavily `search` skill for web research. User preference (2026-08): "dont use tavily" — its OAuth flow blocks. Use curl + browser + provider endpoints directly.
- Alibaba help pages are JS-lazy; curl works if you strip tags with python (re.sub scripts/styles, html.unescape, collapse whitespace) and grep keywords. Console/product pages need login — don't bother.
- Alibaba free quota is regional: CN free quota is Beijing-only; international free quota is on the Singapore deployment. Check deployment scope before recommending.
- CNY prices: convert at ~7.2 CNY/USD when comparing to USD providers.
- **A key that answers `GET /v1/models` with 200 is not a funded key.** Model-list access proves authentication only. Probe with one minimal paid call (`chat/completions`, `max_tokens: 5`, the model the app actually uses): `200` = funded; `429` + `type: insufficient_quota` + `code: credit_balance_exhausted` = valid key, zero credits. Balance endpoints reject secret keys by design (`/v1/dashboard/billing/credit_grants` -> 403 session key; `/v1/organization/costs` needs an admin key), so report *usable now*, never a dollar figure you could not read.
- **Check whether the app silently falls back when the key is dead.** A `catch` on provider `429`/`5xx` that returns deterministic/templated output keeps producing records marked success, so "it's still generating reports" is not evidence the key works — grep the fresh output for the fallback wording before concluding.

## Support files

- `references/qwen38-max-pricing.md` — worked example: Qwen3.8-Max access options with exact verified numbers (OpenRouter, Alibaba, Novita) and the curl commands used.
