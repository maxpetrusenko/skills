# Ollama GGUF imports behind OpenAI-compatible gateways

Use this reference when importing a downloaded GGUF into Ollama and exposing it through a small OpenAI-compatible gateway/proxy.

## Pattern captured

A 35B MoE Qwen GGUF was installed on a 16GB Mac mini through Ollama and exposed via a bearer-token proxy at `/v1/chat/completions`. The useful durable lesson was not the exact model, but the import-and-verification pattern.

## Procedure

1. Pick the quantization by RAM/disk budget before downloading.
   - On small Apple Silicon machines, a ~10-11 GiB GGUF may be operationally better than a 19-22 GiB Q4 file even when Q4 has better quality.
   - Leave enough free disk for Ollama blob copy/manifest work and runtime swap pressure.

2. Download resumably.

```bash
curl -L --fail --continue-at - --retry 5 --retry-delay 10 \
  -o /path/to/model.gguf \
  'https://huggingface.co/<repo>/resolve/main/<file>.gguf?download=true'
```

3. Create an Ollama `Modelfile` from the GGUF, but do not assume `TEMPLATE {{ .Prompt }}` is good enough for chat models.

4. If the first smoke leaks `<think>`, `<|im_start|>`, `<|endoftext|>`, repeats assistant turns, or ignores OpenAI-chat message boundaries, rebuild with a known-good chat template from a related official Ollama model.

Example template extraction/rebuild pattern:

```bash
OLLAMA=/Applications/Ollama.app/Contents/Resources/ollama
$OLLAMA show --modelfile qwen3:8b > /tmp/qwen3.modelfile
$OLLAMA show --modelfile imported-model > /tmp/imported.modelfile
# Use the imported model's FROM blob line, then copy the qwen3 TEMPLATE + stop-token block.
# Keep/import generation params intentionally; add stop <|endoftext|> if leakage appears.
$OLLAMA create imported-model -f /path/to/rebuilt.Modelfile
$OLLAMA stop imported-model || true
```

5. Restart or stop any loaded runner before re-testing. Ollama can keep a stale manifest/template in memory.

6. Add gateway aliases only after the raw Ollama endpoint is clean.
   - First verify `http://127.0.0.1:11434/v1/chat/completions` with the exact Ollama model.
   - Then verify the local proxy endpoint.
   - Then verify the public/tunnel endpoint.

7. Public smoke should test more than model listing.

```bash
curl -sS https://<gateway>/v1/chat/completions \
  -H "Authorization: Bearer $KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"alias","messages":[{"role":"user","content":"What is 3+4? Answer with one word."}],"stream":false,"max_tokens":64,"think":false}'
```

Expected: non-empty final `message.content`, no reasoning-only truncation, `finish_reason=stop`, and the returned `model` maps to the intended backing model.

## Pitfalls

- **Manifest success is not chat success.** `ollama create` can succeed while chat formatting is broken.
- **Thinking models may hide failure.** A short `max_tokens` can return only `reasoning` and empty `content`; test with enough tokens and `think:false` when you need final-answer behavior.
- **Proxy and raw Ollama can diverge.** If raw Ollama works but proxy/public returns reasoning-only output, restart/stop loaded model and restart the proxy before changing code.
- **Do not persist bearer tokens in notes/skills.** Fetch from LaunchAgent/env only for ephemeral verification.
- **Use curl for Cloudflare/public smoke if Python urllib gets WAF/403 behavior.** Treat that as a verification-client quirk, not as proof the gateway is down.
