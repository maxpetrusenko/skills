# Verifying "agent X beats Hermes" benchmark claims (atomic-agent case, 2026-08-17)

Max asked whether "atomic agent" (69.8% GAIA L1 with local Qwen 3.6-35B) really beats Hermes (58.5%)
and whether to switch. Verdict: the claim is REAL and reproducible (vendor-published, controlled,
raw artifacts published), but narrow (local-model agentic loops) and it does not justify switching
the article pipeline. The companion OpenClaw 67.2% claim was UNVERIFIABLE from primary sources.

## The claim, verified

- Repo: `AtomicBot-ai/atomic-agent` — MIT, TypeScript, ~2.3k stars, active (pushed 2026-08-16),
  Node >= 25.7, install via `curl -fsSL https://atomicagent.io/install | sh` (the public npm name
  check failed; the release-archive installer is the official path). Local-first agent: llama.cpp /
  TurboQuant backend, TUI/CLI, playwright-core browser, memory fabric, skills, MCP, Telegram.
  `/import` migrates sessions/cron/keys from Hermes or OpenClaw — it is a peer ecosystem, not a
  drop-in successor.
- Benchmark: `eval-agents/docs/GAIA-L1-EXPERIMENT.md` + release `gaia-l1-eval-2026-06-11`
  (10.8MB raw per-task matrices + NDJSON traces + env snapshot). Controlled: SAME local
  Qwen3.6-35B-A3B UD-Q4_K_XL on the same llama-server, GAIA 2023 validation L1 (53 tasks),
  max-steps 40, 15-min timeout, deterministic scorer (official GAIA port), sequential runs.
  Result: 37/53 = 69.8% vs 31/53 = 58.5%; ~217s vs ~351s per task; head-to-head 15 atomic-only /
  9 Hermes-only.
- Credibility: caveats are documented in-repo (Hermes temperature uncontrolled — not configurable
  in Hermes config; single run per config, no multi-seed; web-dependent tasks; 4-bit quant).
  This is a fair, reproducible vendor benchmark, not marketing. Treat as "plausibly true for
  local-model GAIA L1 on that hardware", not as settled truth across setups.
- Hermes 58.5% (31/53): confirmed as the number produced by that same run (vendor harness drove
  `hermes chat` against the shared daemon with blank-slate memory).

## The OpenClaw 67.2% claim

NOT verifiable: openclaw/openclaw repo tree (~32k files), README, and docs.openclaw.ai contain zero
GAIA/benchmark mentions. Report as unsubstantiated until Max supplies the source.

## Trial note

Not trialed: the eval quant (35B-A3B) needs ~20GB+ RAM/VRAM — a 16GB M2 Pro is too small for a fair
local trial; the mini is the right host. If trialing later: install, `atomic-agent models pull
qwen-3.5-4b` (small enough for 16GB), run a time-boxed toy task (`atomic-agent run`), measure
latency + output quality, and compare against what Hermes produces for the same prompt.

## How to verify any such claim (checklist)

1. Repo reality: license, activity, install path that actually works on target hardware; check
   RAM/VRAM against the model size quoted in the eval.
2. Eval methodology: are model/daemon/dataset/budget/timeout held constant across agents? Is
   scoring deterministic (no LLM judge in the scoring path)? Are raw artifacts published
   (traces, matrices, env snapshot)? Are caveats stated or hidden?
3. Cross-check companion claims against primary sources (OpenClaw: nothing found).
4. Trial only if installable AND hardware-feasible; time-box it; measure latency + output quality.
5. Verdict frame: a benchmark win on one model class (local small models) does not equal fit for a
   workflow that lives in Hermes-specific infrastructure (skills, gates, rating, deploy ops).
   Switch only when the new runtime demonstrably improves the actual pipeline, not the leaderboard.
