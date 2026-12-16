# LLM Langfuse Tracing — Flag-Gated Pattern for Self-Hosted Apps

Pattern for wrapping LLM calls in Langfuse with no SDK, flag-gated, safe to ship without keys.

## The Pattern

**File: `lib/llm-tracing.js`** (plain ESM JS — NOT `.ts`)

```js
const ENABLED = process.env.LANGFUSE_ENABLED === 'true';
const HOST = process.env.LANGFUSE_HOST || 'https://cloud.langfuse.com';
const PUBLIC_KEY = process.env.LANGFUSE_PUBLIC_KEY || '';
const SECRET_KEY = process.env.LANGFUSE_SECRET_KEY || '';
const ORG_ID = process.env.LANGFUSE_ORG_ID || '';
const PROJECT_ID = process.env.LANGFUSE_PROJECT_ID || '';

export async function traceChatCompletion(input) {
  if (!ENABLED || !PUBLIC_KEY || !SECRET_KEY) return;

  const { provider, model, messages, response, latencyMs, metadata } = input;

  try {
    const url = HOST.replace(/\/$/, '') + '/api/public/ingestion';
    const auth = Buffer.from(`${PUBLIC_KEY}:${SECRET_KEY}`).toString('base64');

    fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Basic ${auth}`,
        'X-Org-Id': ORG_ID,
        'X-Project-Id': PROJECT_ID
      },
      body: JSON.stringify({
        batch: [{
          id: crypto.randomUUID(),
          timestamp: new Date().toISOString(),
          type: 'generation',
          payload: {
            name: 'concierge',
            model,
            provider,
            inputMessages: messages,
            output: response,
            latencyMs,
            ...metadata
          }
        }]
      })
    });
  } catch (err) {
    // NEVER throw — tracing must never disrupt the LLM call
    console.error('[llm-tracing] Langfuse trace failed:', err);
  }
}
```

## Wire into the LLM call site

```js
async function callDeepSeek(messages) {
  if (!config.deepseekKey) return '';
  const model = config.deepseekModel || 'deepseek-v4-flash';
  const start = Date.now();
  const response = await fetch('https://api.deepseek.com/chat/completions', { ... });
  const latencyMs = Date.now() - start;
  const text = (data.choices?.[0]?.message?.content || '').trim();

  // Fire-and-forget — trace must not block the reply
  traceChatCompletion({
    provider: 'deepseek',
    model,
    messages,
    response: text,
    latencyMs,
    metadata: { source: 'website-chat' }
  }).catch(() => {}); // second safety net

  return text;
}
```

## Config knobs

| Variable | Default | Notes |
|----------|---------|-------|
| `LANGFUSE_ENABLED` | `false` | Master toggle — **off by default**, safe to ship without keys |
| `LANGFUSE_HOST` | `https://cloud.langfuse.com` | For self-hosted Langfuse instances |
| `LANGFUSE_PUBLIC_KEY` | *(from Doppler)* | `pk-lf-...` |
| `LANGFUSE_SECRET_KEY` | *(from Doppler)* | `sk-lf-...` |
| `LANGFUSE_ORG_ID` | *(from Doppler)* | Org ID |
| `LANGFUSE_PROJECT_ID` | *(from Doppler)* | Project ID |

## Coolify env setup

```bash
# Read-only list
coolify app env list dj6dgxzvwuyn7e43shdtbu4m

# Enable tracing
coolify app env set dj6dgxzvwuyn7e43shdtbu4m LANGFUSE_ENABLED=true
# Also set PUBLIC_KEY, SECRET_KEY, ORG_ID, PROJECT_ID if not already in Coolify env
```

## Key rules

1. **No SDK** — plain `fetch` against `/api/public/ingestion` keeps deps zero.
2. **`LANGFUSE_ENABLED=false` default** — no-op gate means the app ships without crashing when keys are absent.
3. **Never throw** — try/catch at top level, `.catch(() => {})` at call site.
4. **Fire-and-forget** — `await` the trace but return the reply immediately; the trace runs in background.
5. **Use `.js`, not `.ts`** — Node's ESM resolver can't handle `.ts` imports from `.js` files without ts-node/esm. Keep new tracing wrappers as `.js`.
6. **Timing** — capture `Date.now()` before and after the fetch for accurate `latencyMs`.

## Session evidence (Tantra Studio, 2026-08-11)

- DeepSeek tracing added to `src/concierge.js` → `callDeepSeek()`, commit `66d1b37`
- `lib/llm-tracing.js` created; `docs/langfuse-concierge-tracing.md` created
- Syntax check: `node --check src/concierge.js lib/llm-tracing.js` → OK
- Tests: `node tests/concierge.test.mjs` → `ALL CHAT TESTS PASSED`
- Local smoke: server on port 3199, `/api/public/chat` returns fallback reply correctly (tracer no-ops without key)
- Deploy: `git push` → GitHub Actions "Fast Coolify Deploy" → `completed` ✅
- App health: `curl -s https://app.tantrastudio.app/api/status` → `{"ok":true,...}` ✅
