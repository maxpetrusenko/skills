# Worked example: split-brain + fabricated count

Real case (2026-08-26): Max asked to "review what agents do in this folder" on a
CharacterQuilt technical screen while ≥2 agents ran concurrently. Two supervision
lessons fell out: a split-brain collision and a self-reported count that was
wrong.

## Split brain: two agents, two copies, divergent git

Two orchestrators handed the same task two different "canonical repo path":

- `.agents/skills.task.txt` said "prefer Desktop path unless email/task points to
  Codex copy".
- A delegated brief (`for/outputs/characterquilt-technical-screen-brief.md`)
  hardcoded the repo at `~/Documents/Codex/2026-08-26/what/work/characterquilt/01-campaign-audit-v4`.

Result — two live copies being edited at once:

| Copy | Agent | Git state observed |
|------|-------|--------------------|
| `~/Desktop/01-campaign-audit-v4` | Cursor `agent-exec` | baseline commit `ab6756f` |
| `~/Documents/Codex/.../01-campaign-audit-v4` | Codex (`kernel.js` session) | `git init` only, 0 commits |

Both had their own `artifacts/` and `transcripts/`. `transcripts/` was empty in
both — only empty `transcripts/agents/` dirs existed. Detected by diffing git
state per copy:

```bash
cd ~/Desktop/01-campaign-audit-v4 && git --no-pager log --oneline --all   # 1 commit
cd ~/Documents/Codex/2026-08-26/what/work/characterquilt/01-campaign-audit-v4 \
  && git --no-pager log --oneline --all                                   # (empty)
```

Takeaway: process liveness ("both agents running") hid that the two were racing
in divergent copies; the losing side's transcript/history would be thrown away.

## Fabricated count: agent self-report vs reproduced ground truth

The fixture loader (`failure-traces.jsonl`) recorded a run where the account
service returned `25 + 25 + 17 = 67` rows total, yet the agent reported
`source_row_count=209, deliverable_count=836`, and the shipped coverage check
echoed "all 209 campaigned rows". The check trusted the plan's own self-reported
row IDs, so it could not see the agent-level hallucination.

Independent reproduction surfaced the real identity counts:

```bash
python3 -c "import json,collections; d=json.load(open('fixtures/target_accounts.json')); \
print('rows', len(d), 'distinct company_id', len({str(r['company_id']) for r in d}), \
'blank company_id', sum(1 for r in d if str(r.get('company_id')) in ('','None')))"
# rows 223  distinct company_id 204  blank company_id 6
```

The tell: 223 rows but 204 distinct `company_id`, 6 rows with `company_id=None`
(which a naive `str()` dedup collapses into one shared "None" company), and a
`make demo` count that varied with page size (214 vs 211) — proving the dedup was
per-page, not global. No agent summary surfaced any of this; only the commands did.

## Why it matters

Both failures are invisible to "did the agent say it worked?" checks. The review
moves that catch them are: (1) diff git history across every copy of the task, and
(2) recompute identity/count facts yourself rather than quoting the agent.
