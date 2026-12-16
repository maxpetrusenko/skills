# WA lane test architecture — prod-divergence fix (2026-08-16)

Evidence + plan for the session where Max said "golden paths don't really
work" and set the standard "for every line of code we add we need unit tests
and e2e". The core problem: the eval harness tested a DIFFERENT machine than
prod.

## The divergence (why golden paths lied)

- `docs/evals/golden.json` + `run_evals.py` call the BARE deepseek LLM with
  the tantra-reply persona. Prod (wa-cli-loop.sh) runs a deterministic
  pipeline FIRST: collector → policy gate → scripted matcher → intent gate →
  DeepSeek draft → send. None of that runs in the eval. A golden case can
  pass on the bare LLM while prod silently sends a canned reply or nothing.
- The audio/multi-lang layers (download → ffmpeg → whisper-multi → qwen3
  translate) live entirely outside the eval.
- Result: "logic looks ok, but in prod it doesn't work the same way" — the
  exact symptom Max reported across 2026-08-14..16 (missed replies, fresh
  greetings on follow-ups, "listen to audio" apologies).

## The reference pattern that works (ai-math-tutor)

`~/Desktop/Projects/ai-math-tutor/eval/langchain_golden_eval.py` is the
house pattern to copy:

- Golden fixture (`eval/fixtures/langchain_golden_turns.json`) with typed
  GoldenCase fields (subject, grade_band, latest_student_text, history,
  student_profile, expected_concept, expected_prompt_contains,
  expected_reply).
- The eval calls the SAME functions prod calls: `build_tutor_messages()`
  then `build_draft_tutor_reply()` (deterministic "draft" provider) or live
  gemini/openai. Deterministic mode requires EXACT reply match; live modes
  are rubric-scored (`score_tutor_turn`, 1-5 dims, pass bar: no dim <3,
  Socratic avg ≥4, Correctness avg ≥4).
- Exit code non-zero on any fail → CI gate. Plus a latency benchmark gate
  (EVAL.md): required events + p50/p95 kill criteria.

## Slice 1 shipped 2026-08-16 — shared module + real tests

- `wa_pipeline.py` (canonical `~/Desktop/Projects/manager/scripts/`, mini
  `~/.hermes/scripts/`): pure functions extracted from the loop's embedded
  heredocs — `classify_audio(mtype, text)`, `detect_language(text)`,
  `is_audio_reference(text)`, `policy_gate(text)`, `policy_gate_both(orig,
  en)`, `scripted_match(text)` + all scripted reply strings (incl. referral
  terms "15% for your first 5 bookings, then 10% after that").
- The loop delegates via `sys.path.insert(0, os.path.expanduser(
  '~/.hermes/scripts')); from wa_pipeline import ...` in the heredocs.
- `tantraStudio/tests/test_wa_pipeline.py` — 43 unit checks (audio
  flagging, language heuristic, audio-ref regex, policy gate incl.
  false-positive cases "mai"/"ade", scripted replies incl. exact terms).
- `test-audio-lane.sh` (`~/.hermes/evals/tantra-whatsapp/` on mini +
  `tantraStudio/docs/evals/` review copy) — now IMPORTS wa_pipeline for the
  logic sections + real whisper-multi transcription against fixtures
  (`fixtures/en-sample.wav`, `ru-sample.wav`); 14 checks.
- Parity principle: because the loop imports the module, the tests exercise
  the code prod runs. Never regress to embedded-copy tests.

## Remaining roadmap (slices 2-5)

2. Rewrite golden evals to drive the REAL pipeline (gate → scripted →
   draft) with a deterministic mode (like the tutor's "draft" provider),
   then a live deepseek mode, rubric-scored, exit non-zero on fail.
3. E2E sandbox: run wa-cli-loop.sh in DRY_RUN=1 against a fixture wacli
   store (temp dir + fixture messages) and assert reply/send decisions.
4. Latency/behavior observability: per-message timings (download → stt →
   translate → draft → send) logged so dev/prod drift is visible.
5. Wire evals into CI (publish-site.yml or a new lane-test job).

## Loop-change ritual (do this every time)

1. Change wa_pipeline.py for pure logic (+ tests in test_wa_pipeline.py).
2. Change wa-cli-loop.sh for orchestration only.
3. `python3 tests/test_wa_pipeline.py` on main Mac.
4. `bash ~/.hermes/evals/tantra-whatsapp/test-audio-lane.sh` on mini.
5. Deploy module first, then loop (module missing = loop python calls fail).
6. Verify 2 clean `poll: cycle done` lines in `~/.hermes/logs/wa-cli-loop.log`.
7. Sync manager copies: `manager/scripts/wa-cli-loop.sh` + `wa_pipeline.py`.
