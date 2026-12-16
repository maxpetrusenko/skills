# WhatsApp agent: approval-first → auto-reply fallback + OpenAI-compatible provider swap

Worked example (TantraStudio Next.js app on Coolify, 2026-08-06). The agent
drafts WhatsApp replies and the owner approves before send. Max's requirement:
"if I don't reply in 5 min, it should reply 5-10 min range max" and "agent
should be on deepseek flash 4". Two reusable patterns emerged.

## Auto-reply fallback (approval with timeout)

Design that keeps approval-first UX but guarantees a response:

- `src/config.js`:
  ```js
  autoReplyAfterMs: Number(env('AUTO_REPLY_AFTER_MS') || 300000),    // 5 min
  autoReplyHardCapMs: Number(env('AUTO_REPLY_HARD_CAP_MS') || 600000), // 10 min
  ```
- On draft creation, `scheduleDraftAutoReply(draft, messages)` anchors the
  window to the LATEST INBOUND timestamp (not draft creation): window start =
  inbound + afterMs, window end = inbound + hardCapMs. Schedule within that
  window with jitter (`+ Math.random() * ...`) so replies feel human, with a
  floor of ~15s so an instant owner approval usually wins the race.
- A `checkAndAutoSendPendingDrafts({ sendFn })` runs on relevant GET/POST
  endpoints (bootstrap, threads, approvals, drafts) and in the server's
  request loop. It fires `sendWhatsAppText` for drafts whose window passed
  and marks them `auto-sent` — with a **double-send guard** (status already
  `auto-sent`/`sent` → skip) and no auto-reply-to-auto-reply loops.
- `sendWhatsAppText` must respect `whatsAppSendMode`: `dry-run` logs instead
  of sending (the app ships dry-run by default; flipping to `live` is the
  explicit go-live switch).
- Pitfall hit: `app/api/threads/[id]/route.js` — new files at deeper route
  levels need correct `../` depth to `src/` (`../../../../src/`, not
  `../../../src/`). Lint/typecheck don't catch it; the full `pnpm build`
  does (module-not-found).

## OpenAI-compatible provider swap (DeepSeek)

The agent calls an LLM via fetch. DeepSeek is OpenAI-compatible, so adding it
is a small provider function, not a new SDK:

```js
// config.js
deepseekKey: env('DEEPSEEK_API_KEY'),
deepseekModel: env('DEEPSEEK_MODEL') || 'deepseek-v4-flash',
agentPrimaryProvider: env('AGENT_PRIMARY_PROVIDER') || 'deepseek',
agentFallbackProvider: env('AGENT_FALLBACK_PROVIDER') || 'openai',
```

```js
// agent.js — deepseek uses chat/completions (NOT the /v1/responses shape)
async function deepseekDraft({ db, style, client, messages }) {
  const response = await fetch('https://api.deepseek.com/chat/completions', {
    method: 'POST',
    headers: {
      authorization: `Bearer ${config.deepseekKey}`,
      'content-type': 'application/json'
    },
    body: JSON.stringify({
      model: config.deepseekModel,
      messages: [
        { role: 'system', content: buildInstructions({ db, style, client }) },
        { role: 'user', content: buildInput(messages) }
      ],
      max_tokens: 240,
      temperature: 0.7
    })
  });
  const payload = await response.json();
  return (payload.choices?.[0]?.message?.content || '').trim();
}
```

Route `generateDraft` by `agentPrimaryProvider` with fallback chain:
deepseek → openai → built-in fallbackDraft. Key gotchas:

- DeepSeek base URL is `https://api.deepseek.com` (chat/completions); a bare
  GET returns 401 = correct, auth required.
- Keep model + provider as env so the operator can switch without a code change.
- The `.env.local` key may be `DEEPSEEK_API_KEY` (37-char `sk-...`). Do not
  print it.

## "Agent didn't reply" — credential-provisioning diagnosis ladder

Same session: Max messaged the number and got no reply. The auto-reply logic
was deployed and `sendMode: live`, but nothing sent. Root cause: **the Meta
WhatsApp Cloud API credentials were never provisioned** — a secrets catalog
listed them as `required` but they had never been filled in. The diagnosis
ladder (in order):

1. `curl https://app.<domain>/api/status` — `whatsapp: false` +
   `sendMode: dry-run` first; after env flip, `sendMode: live` but
   `whatsapp: false` still means creds are missing.
2. Check the secrets store: `doppler secrets download -p <project> -c prd
   --format json --no-file` then inspect key lengths (never print values).
   Absent `WHATSAPP_ACCESS_TOKEN` / `WHATSAPP_PHONE_NUMBER_ID` /
   `META_APP_SECRET` = never provisioned. NOTE: `doppler secrets get
   --only-names` and `--format json` don't work on CLI 3.76 — use
   `download --format json --no-file` and parse the file.
3. Check Coolify env: `coolify app env list <uuid> --show-sensitive`.
   The table truncates long values (~56 chars) — read the full value from
   the RUNNING container: `ssh <host> "docker exec <container> sh -c 'echo
   \$VAR'"`.
4. Webhook receive path: GET `/webhooks/whatsapp?hub.mode=subscribe&
   hub.verify_token=<full-token>&hub.challenge=X` must echo `X` with 200.
   A `{"error":"forbidden"}` while POST works = the GET auth gate blocks
   webhooks (see self-hosted-deploy-ops pitfall 4b).

Resolution: Meta developer console → create app → WhatsApp product → link
the number → copy token + phone ID → provision into the secrets store AND
Coolify env → flip send mode live → redeploy. A "catalog says required"
entry is a plan, not proof the secret exists.

## Verification after change

- `node --check src/agent.js src/config.js` after edits (also catches
  secret-redaction corruption: a patch near `authorization: `Bearer` lines
  can write `***` into the file — display-only masking is NOT file-safe).
- Full `pnpm build` (lint ignores `src/` per project config).
- Health: `curl https://app.<domain>/api/status` → providers map shows
  `sendMode` and provider booleans; `whatsapp: false` + `sendMode: dry-run`
  means logic is live but nothing actually sends yet.
- Coolify: `coolify deploy uuid <app>`; poll `coolify deploy get <uuid>`
  until `finished` (takes ~3 min; a build that fails leaves the old container
  running — check the deploy status, don't assume push = deployed).
