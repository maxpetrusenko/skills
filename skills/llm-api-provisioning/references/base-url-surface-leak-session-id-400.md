# Per-surface base_url override leaking onto chat completions (400 session_id TYPE_INT64)

Observed 2026-08-22 on Max's MacBook Pro control plane. A config-design landmine: a
`<PROVIDER>_BASE_URL` override set for ONE surface (image-gen) globally hijacked the
chat surface for any model routed through that provider label. Not a Hermes code bug.

## Symptom

The FIRST prompt of a session dies with a non-retryable 400:

```
Invalid value at 'session_id' (TYPE_INT64), "20260822_170815_e2aaab"
status: INVALID_ARGUMENT
details: [{"@type": "type.googleapis.com/google.rpc.BadRequest",
  "fieldViolations": [{"field": "session_id",
    "description": "Invalid value at 'session_id' (TYPE_INT64), ..."}]}]
```

Logged as `provider=openrouter base_url=https://generativelanguage.googleapis.com/v1beta/openai`
`model=z-ai/glm-5.2`. Swapping the main model to a native provider (deepseek, `base_url=''`)
fixes every subsequent turn — which is exactly why a "model was just switched" note
coincides with recovery.

## Root cause

Hermes injects a **string** `session_id` into the OpenAI-wire chat-completions body for
openrouter/nous attribution. Some OpenAI-*compatible* endpoints — Google Gemini's
`generativelanguage.googleapis.com/v1beta/openai` at the top — validate `session_id` as
an **int64** and reject the string id. Any provider that does NOT speak the relaxed
OpenAI-extended body will 400 here.

Why "first prompt"? Timing, not a special first-turn path: at session start the main chat
model routed through `provider=openrouter`, while `OPENROUTER_BASE_URL` in `~/.hermes/.env`
still pointed at Gemini's OpenAI-compatible endpoint. That env var is GLOBAL — even though
it was set (2026-08-21) purely so Gemini **image** models would work through
`image_gen/openrouter` (a `surface: images` scope), it also hijacked chat-completions for
any model claiming `provider: openrouter`. So the chat model hit Gemini, Gemini rejected the
string `session_id`, and the turn failed before the model switch landed.

## The landmine

`OPENROUTER_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/` is still in
`~/.hermes/.env`. Current default is safe ONLY because `model.default/provider` is deepseek.
If anyone points a main **chat** model at `provider: openrouter`, the 400 returns.

## Rule / fix (config-design, not code)

- Keep **chat** models on native providers (gemini, deepseek, etc.). Never route a chat model
  through `provider: openrouter` while `OPENROUTER_BASE_URL` points at a non-OpenRouter host.
- Reserve the openrouter→Gemini base_url hack for **image-gen only**. The `image_gen`
  section already scopes to `surface: images` — keep that scope; do NOT let the env override
  drift back onto the chat surface.
- If a chat model must use openrouter later, unset/rotate the rogue base_url or point it at
  the real OpenRouter endpoint with a real key.
- Prefer building the request client with the base_url as an explicit per-path arg rather than
  relying on a global `<PROVIDER>_BASE_URL` env that every surface reads. A surface-scoped
  config stays on its surface.

## Diagnostic commands

```bash
# What was the failing call using?
grep -n "base_url=.*generativelanguage\|provider=openrouter" ~/.hermes/logs/agent.log | tail -20
grep -n "TYPE_INT64" ~/.hermes/logs/errors.log | tail -5

# Is the landmine armed? (value is a URL, not a secret; key redacted)
grep -E "^OPENROUTER_BASE_URL=" ~/.hermes/.env | sed -E 's#(https:/?)[^ ]*#\1***#g'

# Current chat model route (native provider is safe)
grep -nE "^model:|provider:|base_url:" ~/.hermes/config.yaml | head
```

## Verify with a live call

`hermes chat -q 'Reply with exactly OK' -Q` against the intended provider/model. A provider
can authenticate yet still 400 on the request body, so always run a real one-shot, not just
`hermes doctor` / raw key auth.

## Non-lessons (do NOT record)

- Not "Hermes is broken" and not "openrouter doesn't work." It's a specific provider-label /
  base_url mismatch. Do not harden it into a tool-refusal.
