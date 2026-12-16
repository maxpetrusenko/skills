# Writing and voice skill inventory

Last audited 2026-12-15/16. `pro` = Max's MacBook, `mini` = `maxiclaw`.

## 10-skill matrix

| Skill | Repo (`~/Desktop/Projects/skills/skills/`) | pro `~/.claude/skills/` | pro `~/.agents/skills/` | pro `~/.hermes/skills/` | pro `~/.codex/skills/` | mini `~/.claude/skills/` | mini `~/.hermes/skills/` | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `writing-studio` | `skills/writing-studio/` (new umbrella) | pending sync | pending sync | pending sync | missing | pending sync | pending sync | Umbrella router, house rules, voice profile |
| `unslop` | `skills/unslop/` (v2.0.0 updated + `references/medium-permanent-bans.md`) | `8,602 B` (Nov 13, pre-sync) | missing | `12,466 B` (Nov 13, pre-sync) | missing | `8,588 B` (Sep 6, missing `human-typing` tag) | `12,466 B` (Nov 13) | Canonical updated in repo; mini repo has untracked `11,857 B` copy |
| `human-typing` (v1) | missing (canonical in Notion `417272b5-6797-8168-8afb-f1258d7b6ab8`) | `24,936 B` (Dec 6) + umbrella pointer | symlink `SKILL.md -> ~/.hermes/...` (`9,563 B` stale) | `software-development/human-typing` (`9,563 B`, Nov 18) | missing | missing | `software-development/human-typing` (`9,563 B`, Nov 18) | Drift alert: pro Claude copy (`24.9 KB`) vs Hermes copy (`9.5 KB`) |
| `human-typing-v2` | `skills/human-typing-v2/` (`SKILL.md` + 2 refs) | symlink -> repo | symlink -> repo | `software-development/human-typing-v2` symlink -> repo | missing | missing | dangling if synced via symlink | Author-stage Max voice + anti-detection; replace Hermes symlink with copy before sync |
| `humanizer` | `skills/humanizer/` (`17,391 B`, v2.1.1 stale) | symlink `SKILL.md -> ~/.hermes/skills/creative/humanizer/SKILL.md` | symlink `SKILL.md -> ~/.hermes/skills/creative/humanizer/SKILL.md` | `creative/humanizer` (`34,485 B`, v2.5.1, Nov 13) | missing | missing | `creative/humanizer` (`34,485 B`) | Overlaps `unslop` 31 patterns; keep optional/reference only, never stack |
| `anti-slop-prose-check` | missing | missing | missing | file `29,881 B` (Nov 23) | missing | missing | file `29,881 B` (Nov 23) | Python counter `anti_slop_check.py` + Medium rubric; delegates Medium to V6 |
| `favorite-writers-voice` | missing | missing | missing | file `5,156 B` (Sep 6) | missing | missing | file `5,156 B` (Sep 6) | Manson/Denning Medium polish; delegates Medium to V6 |
| `no-ai-slop` | missing | missing | symlink -> `~/Desktop/Projects/oss/no-ai-slop` | file `6,546 B` (Nov 4) | symlink -> `~/Desktop/Projects/oss/no-ai-slop` | missing | file `6,546 B` | Thin 2-pass Medium controller (`unslop` -> `anti-slop-prose-check`); delegates to V6 |
| `memory-unslop` | missing | file `2,670 B` (Nov 10) | missing | file `2,670 B` (Nov 10) | file `2,670 B` (Nov 10) | unverified | unverified | Memory distillation consumer; calls `unslop` first |
| `natural-voice` | missing | file `9,579 B` (Dec 5) | missing | missing | missing | unverified | unverified | F5/Kokoro TTS prosody; calls `unslop` first |

## Sync mechanisms and host behavior

- **`~/Desktop/Projects/skills/scripts/load-skills.sh`:** Project-local distributor only (`<codex-home>/skills`, `<project>/.claude/skills`, `<project>/.cursor/skills`, `<project>/.agents/skills`). Copies via `rsync -a` by default or links with `--symlink`. Does not update global `~/.claude/skills/`, `~/.agents/skills/`, or `~/.hermes/skills/`.
- **`~/.hermes/scripts/hermes_skill_fleet_sync.sh` (`com.hermes.skill-fleet-sync`):** Runs every 1,800s on `pro` via LaunchAgent. Performs non-destructive union sync (`rsync -az --update`) of `~/.hermes/skills/` across `maxiclaw` and `contabo-vmi3203669`. Because it preserves symlinks verbatim, any symlink inside `~/.hermes/skills/` pointing to `/Users/maxpetrusenko/Desktop/Projects/skills/...` breaks on `maxiclaw` (`/Users/maxsmacmini/...`) and `contabo-vmi3203669`.
- **Manual sync required for `~/.claude/skills/` and `~/.agents/skills/`:** `hermes_skill_fleet_sync.sh` does not sync `~/.claude/skills/` across hosts, which caused `unslop` and `human-typing` drift between `pro` and `mini`.

## Runtime hooks and hard-coded couplings

- **`~/.local/bin/johto_df/llm.py` (line 97):** Calls `_read(SK + "/unslop/SKILL.md", 3500)` where `SK = os.path.expanduser("~/.claude/skills")`. Everything past character 3,500 is silently truncated from Johto draft prompts. That is why `unslop/SKILL.md` keeps frontmatter, pointer, Medium V6 redirect, all 7 Core & Late-2026 rules, Core Process, Adding Soul, and High-Impact Ban Summary strictly under 3,500 chars (3,412 chars in v2.0.0).
- **`~/.claude/hooks/rules_style_lib.py` (`c_unslop`):** Advisory regex checks for em dashes, curly quotes, chatbot phrases, 12 AI vocab words, `serves as`/`stands as`, `not just X but Y`, and decorative heading/bullet emojis.
- **Johto gates:** `johto_steps_values_guard.py`, `johto_lane_text_guard.py`, `johto-unslop-check`, and `johto-skill-proof` enforce `.unslop.ok` proof and correlational wording lints.

## Known drift alert: `human-typing` v1

- Pro `~/.claude/skills/human-typing/SKILL.md` is `24,936 B` (Dec 6) and contains `Observations (correlational, data 2026-11-20)`, `AI Detection log`, and `Studio list editor`.
- Pro `~/.hermes/skills/software-development/human-typing/SKILL.md`, pro `~/.agents/skills/human-typing/SKILL.md` (symlinked to Hermes), and mini `~/.hermes/skills/software-development/human-typing/SKILL.md` are stuck at `9,563 B` (Nov 18).
- Notion page `417272b5-6797-8168-8afb-f1258d7b6ab8` remains the canonical source for `human-typing` v1.
