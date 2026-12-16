---
name: memory-unslop
description: Review and distill an agent's private memory (MEMORY.md, USER.md, CLAUDE memory, Codex memories, Grok profiles). Routes every entry to exactly one home (GBrain fact, AGENTS.md rule, per-agent private memory in Notion, or drop) and rewrites it shorter with unslop. Use for "memory review", "clean memory", "unslop memory", "dedupe facts", or when a memory file nears its cap.
version: 0.1.0
author: Max Petrusenko fleet (2026-11-10)
metadata:
  related_skills: [unslop]
---

# Memory unslop

Goal: less text, more value, one home per fact. Read `~/.agent-fleet/MAP.md` first.

## Homes (Max 2026-11-10)
| Kind | Home | Test |
|---|---|---|
| Fact: path, id, account, host, port, command, incident, project state | GBrain page (`gbrain put <slug>`; prefer an existing slug from `gbrain search`) | Another agent would need it too |
| Rule: how all agents must behave | pro `~/Desktop/AGENTS.md` | It's an instruction, not a fact |
| Private: how this one agent should work for Max | Notion: AI Infra / Agent Memory / Memory Review, row tagged with the agent | Only this agent's behavior |
| Drop | nowhere | Duplicate of AGENTS.md/GBrain, stale, superseded, or no future use |

Hot cache: the local memory file keeps only the pointer line plus private entries and a few facts most turns need. Every hot fact also has its GBrain home.

## Process
1. Collect entries: split on `§`, bullets, or one memory file per entry. Keep the source path.
2. For each entry check duplicates: `grep -n` in AGENTS.md and MAP.md, `gbrain search "<key terms>"`. A duplicate goes to Drop, citing where it already lives.
3. Pick exactly one home (table above). Facts that are dated or describe incidents keep their date.
4. Distill with the `unslop` skill, plus these memory rules:
   - One line. Fact first. Keep exact paths, ids, commands and dates verbatim.
   - Cut why-stories, hedges, "note that", "important", "always remember", restated context.
   - Merge entries that say the same thing.
   - No secret values, ever (key names only).
5. Write one row per entry to the Notion `Memory Review` table with Status=proposed: Entry (distilled), Original, Agent, Machine, Source, Home, Target (slug, AGENTS.md section or "private"), Reason, Chars before/after.
6. Stop. Max reviews and sets Status=approved, edit or rejected.
7. Apply approved rows only: `gbrain put`/append to the target slug, edit AGENTS.md (pro), rebuild the local memory file from pointer + approved hot/private rows, then set Status=applied. Back up the old file to Notion Archive first.

## Output to Max
Counts per home, chars before/after, the Memory Review link. No other text.
