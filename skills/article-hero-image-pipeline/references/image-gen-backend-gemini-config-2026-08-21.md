# Image-generation backend config: Gemini via openrouter plugin (verified 2026-08-21)

Max's image-gen default changed from the FAL/ComfyUI path to **Gemini (gemini-2.5-flash-image)** served
through Hermes' openrouter-compatible image plugin pointed at Gemini's OpenAI-compatible endpoint. Vision
for verification is **Luna (gpt-5.6-luna via openai-api)**. Full recipe below — this is the stack to use
when generating or verifying article imagery.

## Why this shape

Hermes has NO native `gemini` image-gen plugin. Registered image_gen plugins: openai, openai-codex,
openrouter, deepinfra, fal, xai, krea (nous = subscription). Gemini image models route through
`plugins/image_gen/openrouter`. This machine has no OPENROUTER_API_KEY/FAL_KEY, but GOOGLE_API_KEY exists —
so the openrouter runtime is pointed at Gemini's OpenAI-compatible endpoint.

## Config (in ~/.hermes/config.yaml + ~/.hermes/.env)

```bash
# Vision → Luna (makes vision_analyze use Luna)
hermes config set auxiliary.vision.provider openai-api
hermes config set auxiliary.vision.model gpt-5.6-luna

# Image gen → Gemini
hermes plugins enable image_gen/openrouter
hermes config set image_gen.provider openrouter
hermes config set image_gen.model gemini-2.5-flash-image
hermes config set image_gen.openrouter.surface images --force

# Append to ~/.hermes/.env (never echo the value):
#   OPENROUTER_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
#   OPENROUTER_API_KEY=<GOOGLE_API_KEY value>
```

`surface=images` is MANDATORY: the default chat-completions surface makes Gemini 400 with
`INVALID_ARGUMENT: Unknown name "image_config"`. Gemini's OpenAI-compat endpoint serves image generation on
`POST /images/generations`. Use the Gemini-native model id `gemini-2.5-flash-image`.

The `hermes config set image_gen.*` "not a recognized config key — saved anyway" warning is expected;
`image_gen` is an `_EXTRA_KNOWN_ROOT_KEY` read by `agent/image_gen_registry.py`.

## Verify with a real call (don't trust config alone)

```bash
hermes chat -q "Use the image generation tool to generate one image: <prompt>. Report the exact file path." -t image_gen -Q
ls ~/.hermes/cache/images/   # real PNG lands here
```
Plugins/config take effect on a NEW session — the current chat session keeps the old backend until reset.

## Pitfalls

- **vision_analyze can 400 `unknown variant 'image_url', expected 'text'` on some JPEGs** — convert to PNG
  first (`PIL: im.convert('RGB').save(out.png)`) and retry. Payload quirk, not a broken backend.
- **Auxiliary config changes apply to NEW sessions.** For same-session Luna verification, delegate the
  vision call to a subagent (delegation model is already gpt-5.6-luna) or run a fresh `hermes chat`.
- **Auth pool on this machine**: gemini, anthropic, zai, kimi-coding, minimax, copilot, nvidia, deepseek —
  no openrouter/fal/nous. If Max later adds a real OPENROUTER_API_KEY the same config works against
  OpenRouter directly with OpenRouter catalog ids (`google/gemini-3-pro-image`).
