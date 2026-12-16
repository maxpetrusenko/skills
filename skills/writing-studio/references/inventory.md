# Writing and voice skill inventory

Catalog of the 10-skill writing family, ownership boundaries, and cross-target sync hygiene.

## 10-skill family matrix

| Skill | Role | Companion / Gate | Status & Notes |
| --- | --- | --- | --- |
| `writing-studio` | Front-door umbrella router, shared house rules, voice benchmarks | Sub-skill checks | Registry canonical umbrella |
| `unslop` | Universal anti-slop gate, 31 structural patterns, 2026 anti-detection rules, long-form caps | `references/longform-permanent-bans.md`, structural prose counters | Core rules stay strictly under 3,500 chars |
| `human-typing` (v1) | Enter and Verify stages: UI focus, calibrated WPM keystroke entry, approval lock, read-back check | Approval confirmation before typing | Keystroke execution only; prose drafting lives in `human-typing-v2` |
| `human-typing-v2` | Author stage: pragmatic-engineer voice anchors, Two-Pass Draft & Strip, classifier traps, sampling tweaks | `unslop`, `human-typing` v1 | Replaces ad-hoc voice rewrites before UI keystroke entry |
| `humanizer` | Legacy Wikipedia-derived AI pattern list and soul tips | Optional reference only | Overlaps `unslop` 31 patterns; never stack after `unslop` |
| `anti-slop-prose-check` | Python structural counter for long-form essay metrics | Long-form editorial framework | Counts artifact framing, meta-lines, antithesis density, stacked taglines |
| `favorite-writers-voice` | Long-form narrative polish and sentence cadence pass | Long-form editorial framework | Delegates hard structural rules to the active editorial framework |
| `no-ai-slop` | Thin two-pass controller pairing `unslop` with metric checks | `unslop`, `anti-slop-prose-check` | Controller wrapper only |
| `memory-unslop` | Concrete factual distillation for saved notes and memory entries | `unslop` (runs first) | Strips conversational filler before saving durable notes |
| `natural-voice` | Spoken TTS script adaptation and pause timing | `unslop` (runs first) | Tunes prose for speech synthesis rather than written forms |

## Sync hygiene across agent targets

- **Distribute real directory copies, not symlinks.** Multi-host sync tools (`rsync -a` or `rsync -az --update`) preserve symlinks verbatim. Any symlink pointing to an absolute workspace path breaks immediately when synced to another machine or container with a different user directory. Always copy real directories into target skill roots when syncing across hosts or runners.
- **Load manifests per project.** Install only the writing skills a repository needs (`unslop`, `writing-studio`, `human-typing-v2`) via project-local skill manifests so unrelated workflows do not accumulate conflicting instructions.
- **Keep core rules within the 3,500-character head budget.** Lightweight prompt loaders frequently read only the first 3,500 characters of `unslop/SKILL.md` when assembling system prompts. Frontmatter, umbrella pointers, all 7 anti-detection rules, core process steps, and the high-impact ban summary must fit before character 3,500, leaving the full 31-pattern catalog below that threshold.

## Consolidation guidelines

- Use `unslop` as the single universal prose gate instead of chaining `unslop` + `humanizer` in series.
- Keep Author (`human-typing-v2`) cleanly separated from Enter & Verify (`human-typing` v1) so prose rules can evolve without changing UI automation safety checks.
- Keep `writing-studio` as a thin router linking to each sub-skill rather than duplicating full checklists inside the umbrella file.
