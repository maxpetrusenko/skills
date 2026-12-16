---
name: llm-api-provisioning
description: "Use when researching LLM API providers, pricing, and keys."
---

# LLM API Provisioning

Find where a model is served, at what price, with what free quota — then provision the key without scattering secrets.

## When to use

- "Where do I get an API key for <model>? Cheap / free tokens / promo?"
- Comparing providers for the same model (price, context length, modalities).
- Adding a new provider key to the local stack (Keychain → Doppler → Hermes .env).

## Workflow

### 1. Probe provider model-list APIs directly (fastest, no search engine)

Search engines get bot-blocked (Bing Cloudflare challenge, DDG duck captcha). Model-list endpoints are authoritative and usually open or auth-trivial:

```bash
# OpenRouter — full catalog with pricing + context length (no auth)
curl -s https://openrouter.ai/api/v1/models | python3 -c "
import json,sys
for m in json.load(sys.stdin)['data']:
    if 'qwen' in m['id'].lower():
        p=m['pricing']; print(m['id'], p['prompt'], p['completion'], m['context_length'])"

# Novita — public listing, no auth needed
curl -s "https://api.novita.ai/v3/openai/models" | python3 -c "..."

# Others to try: api.together.xyz, api.deepinfra.com, api.fireworks.ai, api.groq.com
# (most 401 without a key; OpenRouter and Novita listings work unauthenticated)
```

Parse `pricing.prompt/completion` (USD per token) — multiply by 1e6 for $/M. Compare reseller markup: Novita often prices the same model ~10x OpenRouter.

### 2. Official host pricing + free quota (curl the docs, don't browse)

For Qwen/Alibaba: the CN help pages render server-side and are grep-able with curl, while international pages can be JS-lazy or lag behind for brand-new models:

```bash
curl -sL "https://help.aliyun.com/zh/model-studio/billing-for-model-studio" -H "User-Agent: Mozilla/5.0" \
  | python3 -c "import sys,re,html; t=re.sub(r'<[^>]+>',' ',html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>','',sys.stdin.read(),flags=re.S))); print(re.sub(r'\s+',' ',t))"
```

Look for: `免费额度` (free quota), validity window (e.g. "90 天内"), region restrictions (CN free quota often Beijing-only; international free quota Singapore-only), batch = 50% off, context-cache input discounts. Convert CNY at ~7.2/USD. CN docs usually list new models before EN docs do — check both.

### 3. Compare what matters

- $/M input and output (watch cache-read pricing for 1M-context models)
- Context length + max output tokens
- Multimodal support (text/image/video in)
- Free quota / new-user bonus / subscription plans (e.g. Alibaba "AI Token Plan from $6/mo", "AI Savings Plan up to 47% off")
- Activation friction: official clouds (Alibaba) need one-time Model Studio activation before ANY model works

### 4. Provision the key (fleet mirror flow)

macOS Keychain is the source of truth; mirror to the two stores runtime services read:

1. **Keychain:**
   ```bash
   security add-generic-password -a '<account>' -s '<service>' -w "$KEY" -U
   ```
   Store non-secret host/endpoint info in `~/.hermes/notes/<provider>.md`, never the key value. Confirm with a masked prefix (`... | cut -c1-12`).
2. **Doppler (agent-stack project, prd config):** mirror as `<PROVIDER>_API_KEY` + `<PROVIDER>_BASE_URL`:
   ```bash
   doppler secrets set DASHSCOPE_API_KEY="$KEY" DASHSCOPE_BASE_URL="$BASE" --project agent-stack --config prd --silent
   ```
   Verify with `doppler secrets get <NAME> --project agent-stack --config prd --plain` — `--plain` prints raw values; mask when displaying. `agent-stack` is the Hermes secrets project; `api_keys` holds project-specific/infra keys. Note: `doppler secrets get` requires explicit secret names (no bare listing); use `doppler secrets download --no-file` piped to python to enumerate names.
3. **Hermes `~/.hermes/.env`:** append `<PROVIDER>_API_KEY` and `<PROVIDER>_BASE_URL` — matches the existing `KIMI_API_KEY`/`KIMI_BASE_URL` pattern. Back up `.env` first (`cp .env .env.bak-<tag>-$(date +%Y%m%d)`), `chmod 600` after.
4. **Memory pointer:** add a compact memory entry so future sessions know the backup exists (e.g. keychain service name + notes path).

### 5. Verify with a live call

```bash
KEY=$(security find-generic-password -s <service> -w)
curl -s <base>/chat/completions -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"say OK"}],"max_tokens":8}'
```

Interpretation:
- `401 Unauthorized` → key itself wrong.
- `AccessDenied.Unpurchased` / similar → key is valid, but the service/model needs activation in the provider console (one-time click, may need payment method; free quota doesn't charge). Report this honestly and offer to re-test after activation.

## Pitfalls

- Don't start from search engines for provider research — direct API probes are faster and bot-proof.
- Tavily is NOT used on Max's machine (user preference). Brave API keys rotate via `~/.hermes/scripts/brave-key`; DDG via scrapling. If a search skill suggests Tavily, skip it.
- Never echo a pasted key back in chat output; read it from Keychain into shell variables instead.
- If a key was pasted into chat and mirrored to multiple stores, recommend rotating it in the provider console, then update Keychain → Doppler → .env in one pass.

## References

- `references/qwen38-max-2026-08.md` — concrete provider/pricing/free-quota data for Qwen3.8-Max (OpenRouter, Alibaba Model Studio, Novita).
