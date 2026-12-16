---
name: hermes-skill-library-ops
description: "Use when a skill fails to load or needs locating."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [skills, discovery, symlink, library, macos, curation]
    related_skills: [hermes-agent, hermes-agent-skill-authoring]
---

# Hermes Skill Library Ops

## Overview

Locating, loading, and diagnosing skills in Max's local skill library. Skills live in several roots, `~/.hermes/skills/` can contain **broken symlinks** pointing at remote-host paths, and `skill_view` will report "Skill not found" for those — which is a location problem, not proof the skill is absent. This skill maps the roots, gives the discovery pattern, and records curation-ownership facts learned the hard way.

## When to Use

- `skill_view('<name>')` returns "Skill not found" (sometimes with a truncated/unrelated skill list) but the skill is known to exist.
- You need to know where a skill's canonical copy lives (SKILL.md + companion files like `eval.md`).
- You need to find a skill's real source before reading/quoting it.
- A skill appears in the available-skills index but cannot be loaded by name.

## Skill roots on Max's Mac

| Root | What lives there | Notes |
|---|---|---|
| `~/.hermes/skills/<name>/` | Active skills (incl. symlinks) | May contain stale symlinks to remote-host paths — verify with `ls -la` |
| `~/Desktop/Projects/skills/skills/<name>/` | Canonical local copies (e.g. `no-ai-slop` with SKILL.md + eval.md) | The real source when the `~/.hermes/skills` entry is broken |
| `~/Desktop/Projects/oss/<name>/` | Canonical copies of OSS-derived skills | Alternative fallback root |
| `~/.agents/skills/<name>/` | Shared Hermes/OpenClaw skills | See `hermes-agent-operations` (user-owned; adopt before editing) |

## Diagnosing "Skill not found"

1. **Do not conclude the skill is absent.** A not-found with a truncated/odd skill list is the classic broken-symlink signature.
2. Locate by name across all roots — `search_files(pattern='*<name>*', target='files', path='~')` is the native tool; the shell equivalent is:
   ```bash
   find ~/.hermes/skills ~/Desktop/Projects -maxdepth 4 -iname '*<name>*' 2>/dev/null | head -20
   ```
3. Check whether the `~/.hermes/skills` entry is a stale link:
   ```bash
   ls -la ~/.hermes/skills/ | grep -i <name>
   ```
   A `->` target under `/Users/maxsmacmini/...` (or another host name) is a remote-host path that does not exist locally — the link is broken.
4. Load the canonical copy directly from `~/Desktop/Projects/skills/skills/<name>/` or `~/Desktop/Projects/oss/<name>/`. For detect-mode tools (e.g. `no-ai-slop`), read the companion `eval.md` next to SKILL.md too.
5. Verify the loaded content matches the expected description/frontmatter before relying on it.

## Concrete case (2026-08-14)

`no-ai-slop` was listed in the available-skills index, but `skill_view('no-ai-slop')` returned "Skill not found" with a gstack-only skill list. Root cause: `~/.hermes/skills/no-ai-slop` is a symlink to `/Users/maxsmacmini/Desktop/Projects/oss/no-ai-slop` — a path on the remote Mac mini, absent on the MacBook. Canonical copy found at `~/Desktop/Projects/skills/skills/no-ai-slop/` (SKILL.md + eval.md) and loaded directly. See `references/no-ai-slop-broken-symlink-20260814.md` for the transcript.

## Curation ownership facts

- Skills with `author: Max Petrusenko` in frontmatter, or whose `skill_view` result shows `created_by=None` (e.g. `hermes-agent-operations`, `hermes-agent-ecosystem`, the `source-of-truth-*` family, `no-ai-slop`), are **user-owned**: background-curator patches are refused with "the skill is not curator-managed". Do not retry; recommend `hermes curator adopt <name>` instead.
- A skill being loaded/consulted in a session does NOT make it editable — in-play is not ownership.
- Skills created via `skill_manage action=create` by the curator become curator-managed and are patchable. **A skill assembled by COPYING files or a directory instead of `skill_manage action=create` is registered with `created_by=None` and is therefore user-owned — background curation can never patch it again.** This bites hardest right after a restructure: splitting one skill into a router plus lane skills with plain file tools leaves every NEW lane skill outside curation, so the change meant to keep the library learnable freezes its new halves. Create new skills through `skill_manage` (then move the reference files into them), and after any split check each new skill's ownership before assuming you can maintain it — the refusal message names the skill and offers `hermes curator adopt <name>`.
- Bundled skills (e.g. `hermes-agent`) are always off-limits.

## Restructuring a skill that hit the size ceiling

The ceiling is enforced at SAVE time, not at load time: a patch to an over-limit skill is refused with `SKILL.md content is N characters (limit: 100000)` and every later save to that skill fails too, so the library silently stops learning for that topic. Measure with characters, not bytes — `python3 -c "import pathlib;print(len(pathlib.Path(p).read_text()))"` — because `wc -c` counts bytes and a file full of em dashes reads ~600 chars larger than it is, which is the difference between "has headroom" and "cannot be saved at all".

Shape that fits this library: **one router + lane skills by subject.** The router keeps the trigger, the always-apply invariants, and a routing table; each lane owns its own `references/`. Every reference file gets exactly ONE home. Cross-skill pointers are written as `` `other-skill` → `references/file.md` `` so the reader knows which skill to load — a bare `references/file.md` that lives in a sibling skill is a broken pointer.

Procedure:

1. Capture `sha256` of every file and write the list OUTSIDE the skill tree before touching anything; that list is the only proof of what moved.
2. Move files (copy → verify → remove), never rewrite content while moving it.
3. Rewrite the pointers, then prove it: a checker that accepts the owner-named form, plus per-skill counts that sum to the original total.
4. Verify a worker's "0 dangling pointers" / "nothing lost" claim yourself. Measured: a strict resolver reported 32 dangling where the true count was 6 (all six naming an owner or already annotated), so believing either number without refining the check gets you a wasted fix or a false all-clear.

### THE FLEET-SYNC TRAP — A MOVED FILE COMES BACK WITHIN 30 MINUTES

`~/.hermes/scripts/hermes_skill_fleet_sync.sh` (launchd, every ~30 min) pulls remote→local with `rsync --ignore-existing` and pushes local→remote with **no `--delete`**. A file moved out of a skill therefore returns to its old path from any host that still holds the pre-split tree: the split verifies clean, and one sync interval later the skill has both copies. Cleaning the local tree alone does not fix it.

Fix it in the same change, in this order:

1. Read the script for `HOSTS` (currently `maxiclaw` and `contabo-vmi3203669`) and list each host's copy of the old tree.
2. On each host, tar that skill's `references/` into `~/.hermes/backups/` first, then delete ONLY the files whose content is provably present at the owner path. A same-named file with a DIFFERENT hash is a divergent revision, not a duplicate — `diff -u` it, keep the superset, and stash the loser; deleting on a path match alone destroys the newer text.
3. Run the sync, check the counts, then run it AGAIN to prove idempotence — one pass proves nothing, since the pull that resurrects is the same pass that reports success.

The script can never prune a moved or renamed file, so this recurs on every restructure: budget for the remote cleanup whenever you re-home files between skills.

## Pitfalls

1. Trusting a "Skill not found" without a `find` across the roots — the skill is usually just mislocated.
2. Patching a user-owned skill from background curation — the tool refuses; the correct move is an adopt recommendation in the reply.
3. Reading only SKILL.md when a detect/eval tool has a companion file (`eval.md`) that defines the evidence format.
4. Treating a broken symlink as a reason to avoid the skill — the canonical copy is one `find` away.
5. Treating an "Ambiguous skill name: N skills match across your local skills dir and external_dirs" refusal as "delete the duplicate". When BOTH copies ship with the distribution (optional/bundled skills installed under two categories, e.g. `security/<name>` and `red-teaming/<name>`), neither is junk — load the one you mean by its categorized path (`skill_view('security/<name>')`) or read the SKILL.md by absolute path, and never `rm` a distribution-owned copy. See `references/skill-name-collision-and-wiring-2026-08-24.md`.
6. Measuring a skill's size in BYTES and concluding it has headroom. The limit is characters; a dense file can sit 600 chars over while `wc -c` looks fine, and an over-limit skill refuses every save until it is split.
7. Accepting a worker's "0 dangling pointers" or "nothing was lost" without re-checking the artifact yourself — count the files that exist and resolve the pointers with your own rule (owner-named pointers count as resolved). Both a false all-clear and a false report of 30 breakages cost a fix cycle.
8. Re-homing reference files without cleaning the remote hosts. The fleet sync restores every moved file to its old path within one interval; a restructure is not finished until the remotes are cleaned and two consecutive syncs leave the counts unchanged.
9. Deleting a remote file on a NAME match when its hash differs from the owner copy — that is a divergent revision and the only surviving copy of those edits. Diff, keep the superset, stash the loser.
10. **`skill_manage` applies an operations batch ATOMICALLY: one failing op rolls back the successful ones before it.** A response that says `completed_before_failure: N` while the batch failed means those N changes were undone, not kept — and the frontmatter can still show the edit that landed in a LATER batch, so the skill looks half-updated. Never assume a batch landed because an earlier op in it reported success: split multi-op writes into separate calls when one op's `old_string` is not certain to exist (a guessed Related bullet, a line you have not re-read), and after any failed batch re-view the skill and re-apply the lost ops. A patch whose `old_string` is a heading must re-include that heading in `new_string`, or the section silently merges into its neighbour.

## Verification Checklist

- [ ] Ran `find` across `~/.hermes/skills` and `~/Desktop/Projects` before concluding a skill is absent
- [ ] Checked `ls -la ~/.hermes/skills/` for stale `->` targets (remote-host paths)
- [ ] Loaded the canonical copy when the indexed entry was a broken symlink
- [ ] Read companion files (e.g. `eval.md`) for detect-mode tools
- [ ] Did not attempt to patch user-owned skills; recommended `hermes curator adopt` instead
- [ ] Measured an over-limit skill in CHARACTERS before deciding how to shrink it
- [ ] After a restructure: one home per reference file, pointers name the owning skill, remote hosts cleaned, and two consecutive fleet syncs leave the counts unchanged
