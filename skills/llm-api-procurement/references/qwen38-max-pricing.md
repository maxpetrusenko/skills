# Qwen3.8-Max API access — worked example (verified 2026-08-04)

Model: Qwen3.8-Max — Alibaba flagship, multimodal (text+image+video → text), 1M context.
Access options ranked by cost, verified against live endpoints.

## 1. Alibaba Cloud Model Studio (official — best free quota)

- Console (intl): https://modelstudio.console.alibabacloud.com  |  CN: https://bailian.console.aliyun.com
- API key: console → API Keys. OpenAI-compatible base URL: `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` (intl) or `https://dashscope-us.aliyuncs.com/compatible-mode/v1` (US). Also Anthropic-compatible and native DashScope endpoints exist.
- Free quota: 1M tokens, valid 90 days from activation/model release. CN free quota is Beijing-region only; intl free quota is on Singapore deployment.
- List price (CN, Beijing): 12 CNY (~$1.70)/M input, 36 CNY (~$5)/M output. Batch calls = 50% off. Context cache discounts input tokens.
- Promos: "AI Token Plan" from $6/mo; "AI Savings Plan" limited-time up to 47% off.
- Sources: https://help.aliyun.com/zh/model-studio/billing-for-model-studio (CN table, curl-parseable), https://help.aliyun.com/zh/model-studio/models (base URLs/regions). EN billing page was STALE (didn't list qwen3.8-max) — always cross-check CN.

## 2. OpenRouter (cheapest easy USD access)

- Model ID: `qwen/qwen3.8-max`
- $2.00/M input, $6.00/M output, 1M context, cache-read $0.25/M, max completion 131,072 tokens.
- Not in the free-model tier. Sign up at openrouter.ai, add $5+ credits, generate API key.
- Source: `curl -s https://openrouter.ai/api/v1/models` (live, no auth).

## 3. Novita (reseller — 10x markup, skip)

- `qwen/qwen3.8-max` at $20/M in / $60/M out. Only relevant if already using Novita.
- Source: `curl -s https://api.novita.ai/v3/openai/models` (public, no auth).

## 4. SiliconFlow (CN)

- Could not confirm qwen3.8-max without auth (401 on model listing). Historically cheapest for open Qwen models; worth a check for future models but OpenRouter beat it here.

## Verification commands used

```bash
# OpenRouter live pricing + detail
curl -s https://openrouter.ai/api/v1/models | python3 -c "import json,sys; d=json.load(sys.stdin); [print(m['id'], m['pricing']) for m in d['data'] if '3.8' in m['id'].lower()]"
curl -s https://openrouter.ai/api/v1/models/qwen/qwen3.8-max

# Novita listing
curl -s https://api.novita.ai/v3/openai/models | python3 -c "..."

# Alibaba CN billing: strip tags and grep for the model + 免费额度
curl -sL "https://help.aliyun.com/zh/model-studio/billing-for-model-studio" -H "User-Agent: Mozilla/5.0" | python3 -c "
import sys,re,html
t=sys.stdin.read()
t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
t=re.sub(r'<[^>]+>',' ',t); t=html.unescape(t); t=re.sub(r'\s+',' ',t)
i=t.find('qwen3.8-max'); print(t[max(0,i-200):i+700])"
```

## Key comparison numbers

| Provider | Input/M | Output/M | Free quota | Notes |
|---|---|---|---|---|
| Alibaba Model Studio | ~$1.70 (12 CNY) | ~$5 (36 CNY) | 1M tokens / 90 days | official, regional |
| OpenRouter | $2.00 | $6.00 | none | easiest USD |
| Novita | $20 | $60 | — | reseller, skip |
