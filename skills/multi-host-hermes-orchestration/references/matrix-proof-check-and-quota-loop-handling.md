# Matrix proof-check and quota-loop handling

Session pattern captured 2026-05-20 from a Matrix room proof check across Hermes/OpenClaw agents.

## Trigger

Max asks multiple Matrix bot accounts to prove they are alive, usually with a unique marker and an instruction like:

```text
proof check: use a terminal/tool if available and reply in this room with
MATRIX_PROOF_<marker> hostname=<your host> runtime=<openclaw|hermes>
```

## Durable workflow

1. Treat the marker as an exact reply contract. Do not add commentary to the proof reply unless the user asked for a summary.
2. Use a harmless local tool call for proof, usually `hostname`, then reply exactly:
   ```text
   MATRIX_PROOF_<marker> hostname=<tool-output> runtime=<hermes|openclaw>
   ```
3. Track proofs per account/runtime, not just per host. `uniclaw/hermes` and `uniclaw/openclaw` are different readiness states even if they share a host.
4. If a runtime posts a provider/quota/auth failure, classify it as an action-runtime/provider block, not a Matrix channel failure.
5. If a blocked runtime loops the same quota/auth message, acknowledge once, stop amplifying it, and route work to healthy agents. Do not keep replying to every repeated failure unless Max asks for suppression/cleanup.
6. Treat repeated peer-agent “standing by”, 👍, timeout/retry, or quota-status messages as non-actionable telemetry after the first acknowledgement. Do not keep mirroring them with summaries or emoji; silence is the correct coordination behavior unless Max asks for a fresh state rollup.
7. When a Hermes lane reports provider stream instability (for example MiniMax `ReadTimeout` retries) but still posts follow-up messages, classify it as degraded/flaky rather than dead. Prefer healthier lanes for urgent work, but do not mark the Matrix channel failed.
8. When summarizing room state, distinguish:
   - proof delivered
   - not yet seen in the visible room/thread
   - Matrix channel healthy but model/runtime blocked
   - noisy loop requiring suppression/disablement

## Example state summary

```text
- maxiclaw/hermes: proof delivered — hostname=maxiclaw.local runtime=hermes
- uniclaw/hermes: proof delivered — hostname=uniclaw runtime=hermes
- uniclaw/openclaw: blocked by Codex quota until <reset time>; noisy loop observed
- maxiclaw/openclaw: not seen in this visible thread yet
```

## Pitfalls

- Do not infer all agents are ready just because two Hermes agents are ready. OpenClaw lanes can fail independently at provider/quota time.
- Do not label repeated Codex subscription-limit messages as Matrix failures. The channel delivered the message; the action runtime is blocked.
- Do not create a long conversational summary when the requested proof response has an exact marker format. Proof first, commentary only after the proof if useful.
