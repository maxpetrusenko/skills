---
name: writing-studio
description: Umbrella router for writing, authentic engineer voice, anti-AI-detection, long-form essay caps, TTS prosody, and memory distillation. Picks the target sub-skill, enforces author raw-text priority and platform boundaries, and runs one shared pre-ship check. Use when drafting, editing, or routing any text job.
version: 0.1.0
metadata:
  hermes:
    tags: [writing, unslop, voice, human-typing, anti-ai-detection, pangram, longform, tts]
---

# writing-studio

One front door for writing, voice, and anti-detection. It does not replace sub-skills. It picks the right sub-skill, enforces Rule 1 and platform boundaries, and runs a shared pre-ship check. Sub-skills keep their own `SKILL.md`.

Details live in `references/`:

- `references/inventory.md`: the 10-skill writing family, target coverage, and sync hygiene
- `references/house-rules.md`: shared house rules, conflict priority, and 2026 Pangram/GPTZero findings
- `references/voice-profile.md`: empirical pragmatic-engineer voice metrics and 3 synthetic voice samples

## 1. Route first

Find the matching row, load the target sub-skill, then run section 2 on every output.

| Request | Go to | Check / gate |
| --- | --- | --- |
| General docs, replies, posts, commits, PRs | `unslop` | Structural tell scan, manual prose audit |
| Voice drafting or rewriting (multi-field web forms, technical notes) | `human-typing-v2` + `unslop` (1 pass max) | Burstiness, punctuation, combined-field check |
| Entering approved text with real keystrokes | `human-typing` (v1) | Focus check, calibrated WPM typing, read-back verification |
| Strict human-only evaluation portals | Human-only boundary | Emit raw verified facts/checklists only; no essays, no dictation, no paste/type |
| Long-form essays (drafting, editing, titles, subtitles, review) | Long-form editorial framework + `unslop` | `unslop/references/longform-permanent-bans.md`, automated metric counts |
| TTS scripts and spoken prosody | `natural-voice` (runs `unslop` first) | Spoken cadence and pause rules |
| Memory distillation and notes | `memory-unslop` (runs `unslop` first) | Concrete factual distillation, zero filler |
| Legacy or overlapping skills (`humanizer`, `no-ai-slop`, `favorite-writers-voice`) | Do not stack; route via `unslop`, long-form framework, or `human-typing-v2` | Keep as optional reference only |

Read sub-skills where they live; do not duplicate their full instructions here.

## 2. Shared author pass

Run all five checks before handing off or entering any prose.

1. **Rule 1 check.** Did the human author supply raw text or dictation? Keep their wording, typos, and roughness verbatim. Fix only broken technical identifiers, wrong facts, or explicit edit requests.
2. **Boundary check.** Is the target a strict human-only evaluation form, a standard multi-field web form, or a long-form essay? On strict human-only evaluation portals, stop at raw verified facts and checklists; never draft essays, dictate, or paste/type into the form.
3. **Fresh-draft check.** Never patchwrite by lightly editing an LLM paragraph to pass detection; even ~20% AI phrasing pollutes Pangram's 512-token windows. Either keep raw human text or draft fresh from raw bullet facts.
4. **Single-pass strip.** Run at most one prose edit pass (`unslop` OR `human-typing-v2` Pass 2 strip). Never stack `unslop` and `humanizer` in series.
5. **Verify.** Confirm zero em/en dashes, straight quotes only, no mid-sentence colons, normal casing (unless keeping raw human input), and real burstiness (2-6w fragments mixed with 15-25w sentences).

Apply target-specific execution after the pass:

- Short replies, commits, docs, PRs: run `unslop` rules once, keep concrete facts, stop.
- Multi-field engineering forms: draft fresh from verified facts, run `human-typing-v2` Pass 2 strip, hand off to `human-typing` after author approval.
- Long-form essays: follow your editorial framework together with `unslop/references/longform-permanent-bans.md`.
- Strict human-only evaluation forms: deliver raw verified facts, diffs, or repro steps only; the author writes manually without speech-to-text or automated grammar rewriters.

## 3. Shared house rules and conflict priority

Conflict priority order is `Rule 1 > Platform Boundary > Long-form Framework > unslop > human-typing-v2 > human-typing`.

- Preserve raw human text whenever provided; never plant fake typos or force all-lowercase over smooth LLM syntax.
- Zero em dashes, zero en dashes, straight quotes only (`"` and `'`), zero mid-sentence colons, zero bold-colon inline-header bloat.
- Open with the defect, verdict, or number; zero warm-up and zero neat summary wrap-up paragraphs.
- Use normal casing and real contractions (`don't`, `it's`, `didn't`), plus natural `And`, `But`, or `So` sentence openers when drafting fresh.
- Never extrapolate unverified numbers, files, or links; flag any unverified link explicitly.

Full conflict resolutions and 2026 Pangram/GPTZero findings live in `references/house-rules.md`. Empirical cadence benchmarks and 3 clean engineering voice samples live in `references/voice-profile.md`.

## 4. Review gate and hand-off

Run the matching check for the target surface before reporting done.

1. **Multi-field forms.** Verify plain-text formatting (no stray markdown backticks/asterisks if the target editor mangles them), confirm zero banned structural patterns across all populated boxes, and confirm author approval before keystroke entry.
2. **Long-form essays.** Run structural metric counters for `source_artifact_refs`, `meta_lines`, `antithesis_beats`, and `stacked_aphorisms`, followed by editorial review.
3. **General prose.** Audit AI vocabulary, punctuation bans, sentence-length variance, and closing lines.
4. **Stop after two failed passes.** If prose still trips structural tells after a fresh draft and one strip pass, rewrite from raw bullets or hand raw facts to the human author rather than patchwriting.

Follow `unslop`'s terse reporting rule on hand-off: deliver the artifact path or link plus a 2-4 line status covering what changed, check results, and any unverified links.

## 5. What not to do

- Do not copy sub-skill content into this file. Link to the sub-skill instead.
- Do not stack `unslop` and `humanizer` in series (breaks the one-pass rule and creates detectable phrasing hybrids).
- Do not fake casualness with forced all-lowercase, dropped apostrophes (`dont`/`cant`), or planted typos over polished grammar.
- Do not lower LLM temperature (`1.0` to `0.8`) expecting lower AI detection; lower temperature makes token choices more predictable.
- Do not place absolute symlinks inside synced skill folders (`rsync` across machines preserves symlinks verbatim and leaves dangling links on other hosts).
- Do not let `unslop/SKILL.md` core rules drift past 3,500 characters; prompt loaders that read a 3,500-character head slice truncate everything after that limit.
