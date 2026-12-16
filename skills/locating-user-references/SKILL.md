---
name: locating-user-references
description: Use when Max references a task/issue/artifact by shorthand.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [recall, search, fleet, github, claude-sessions, ambiguous-reference]
    related_skills: [multi-lane-research-orchestration, super-search, brain-ops]
---

# Locating User References

## Trigger

Max frequently references tasks, issues, PRs, files, or artifacts by shorthand
("task 8", "the issue", "that repo", "the takehome"). When the target is not in the
obvious place, do NOT guess-write or ask immediately — run the search order below.
(2026-08-05 case: "task 8" decision-tree task. The first hunt concluded "absent" but
the target existed all along at `~/Desktop/anthropic-codesignal-practice/task08_trees`
— a Desktop ROOT workspace, outside `~/Desktop/Projects`. Max corrected: "in this
workspace there is task08". Desktop-root dirs are a first-class lane, not an
afterthought.)

Skip the full hunt for: direct file paths Max gave, current-repo symbols, tiny edits.

## Thread references — "continue the thread", "where did we leave off?"

A reference to a THREAD has no artifact to grep: the target is a prior session. Do not pick the newest
session by start time, and do not answer from the transcript alone.

1. **List candidates by last-activity, not by start time.**
   `sqlite3 "file:$HOME/.hermes/state.db?mode=ro" "SELECT session_id, max(id), count(*) FROM messages GROUP BY session_id ORDER BY max(id) DESC LIMIT 8;"`
   Message-id order is what puts the thread he was last working in on top; a session started yesterday
   can still be the live one, and `cron_*` rows are noise.
2. **The stalled thread is the one whose LAST message is his, unanswered.** Pull the user turns:
   `sqlite3 "file:$HOME/.hermes/state.db?mode=ro" "SELECT id, substr(content,1,300) FROM messages WHERE session_id='<id>' AND role='user' ORDER BY id;"`
   A session ending on a user message with no assistant reply is a turn that never ran (dead provider,
   killed process); a session ending on the assistant's own question is merely parked. "Continue the
   thread" means the stalled one.
3. **Rebuild the state from artifacts, not from the transcript.** The transcript says where the work
   was; the worktree says where it IS: `git worktree list`, branch tip vs `origin/main`,
   `git status --porcelain`, then the project's own `--check`/test command to measure the gap. Report
   the measured gap and the remaining chain.
4. **Say which thread you read it as, and name the other candidate in one line.** Two CLI sessions can
   both be live, and picking the wrong one spends a whole lane of work.

Depth and the exact queries: `references/message-forensics.md` (Hermes session/gateway threads) and
`references/local-message-stores.md` (iMessage/SMS + WhatsApp databases on this Mac).

## Search order (parallel lanes where possible)

1. **Unique symbols from the user's paste first.** Extract distinctive identifiers they
   quoted — function names, test names, error strings (`score_split`, `ent_before`,
   `test_small_features`) — and grep those. Generic terms (`dtype`, `entropy`, `split`)
   match venv/site-packages noise and burn the search. Zero hits on a unique symbol is
   strong absence evidence. Also grep Claude Code session logs:
   `grep -l "<symbol>" ~/.claude/projects/*/*.jsonl` — a pasted agent conversation may be
   a Claude Code session whose project dir reveals where the work happened.
2. **Local task infrastructure — INCLUDING Desktop root.** `harness-bench/tasks/`,
   `docs/tasks.md` files across projects, `mission-control/tasks/`, dirs matching
   `*task*8*` / `*bench*`. CRITICAL: also scan `~/Desktop` itself (sibling of
   `~/Desktop/Projects`): `find /Users/maxpetrusenko/Desktop -maxdepth 2 -iname '*task*'`.
   Max's anthropic-codesignal-practice pack (`task01_*` … `task08_*`) lives DIRECTLY
   under Desktop, outside Projects — skipping it caused the 2026-08-05 "task 8" miss.
   Read each numbered candidate's `task.json`/README to confirm fit — the same number
   means different things in different suites (harness-bench 08 = add-retry-helper,
   unrelated to another suite's task 8).
2b. **Whole-disk Spotlight — for ARTIFACTS, not for code.** When the reference is a FILE Max
   remembers existing (an ebook, a PDF, a deck, a dataset export, a download, a cover image),
   repo-scoped search cannot see it and a clean grep is NOT evidence of absence: a file that
   only ever lived in an agent's release dir is absent from git history entirely. Run the
   disk-wide lane before reporting anything missing — `mdfind -name <term>` (Spotlight reaches
   `~/Documents/Codex`, iCloud Drive and other work trees), document content search
   `mdfind "(kMDItemContentType=='com.adobe.pdf') && kMDItemTextContent=='*<term>*'c"`
   (also `org.idpf.epub-container`), then prior agent work trees
   `~/Documents/Codex/<date>/<task>/` — their `outputs/` and `work/release/site/` dirs are full
   copies of older site/project lineages — and the factory ledger
   `mission-control/tasks/by-project/<project>-<slug>.md` + `runs/`, which records that a build
   was requested and what it produced. Filter the noise (`| grep -viE 'node_modules|\.git/|\.mp4'`,
   `head -25`) and NAME the candidates back to Max rather than picking one silently.
2c. **Process and person references (a job op, an application, a booking, a live event).** No repo
   points at these: the trail is browser history plus mail plus calendar, and the history timestamps are
   the only proof of what he actually DID and when. Copy the browser DB first — the live file is locked
   while the browser runs:

   ```bash
   cp "$HOME/Library/Application Support/BraveSoftware/Brave-Browser/Default/History" /tmp/h.db
   sqlite3 /tmp/h.db "SELECT datetime(last_visit_time/1000000-11644473600,'unixepoch','localtime'), url, title FROM urls WHERE title LIKE '%<term>%' OR url LIKE '%<term>%' ORDER BY last_visit_time DESC LIMIT 25;"
   ```

   A click on a meeting/booking URL minutes ago means he is IN that call right now; that single row
   outranks the rest of the hunt and changes the shape of the answer (live support, not a recap).
   Chrome/Chromium history sits at the same path under `Google/Chrome/Default/History`. Then mail
   (`gws gmail users messages list --params '{"userId":"me","q":"<term>"}'`) and Calendar for the
   schedule and the counterparty — the organizer's own invite body usually names who is running it.
2d. **Local message stores — the lane for anything a counterparty TOLD him.** Quotes, addresses, prices,
   appointment times and who-is-who arrive by SMS/iMessage and WhatsApp, never by mail. A shorthand like
   "the bunker" or "the one from messages" is resolved here, not in the repo tree. Search by term across
   BOTH the `text` column and the `attributedBody` blob of `~/Library/Messages/chat.db` (a text-only
   WHERE clause silently misses most modern messages), then WhatsApp's `ChatStorage.sqlite`, then the
   Codex outputs of an earlier agent. Rank chats with an INBOUND message most recently first: a same-day
   cold-outreach burst to a dozen businesses is a dozen chat rows, and the one that matters is the one
   that answered. Read-only recipes, epoch handling and blob extraction:
   `references/local-message-stores.md`.
2e. **An agent-written tracker usually outranks re-deriving the list.** `~/Documents/Codex/<date>/<task>/outputs/`
   and `~/Desktop/<project>/` markdown/CSV files record the counterparty names, phone numbers, prices and
   replies already collected for a hunt in progress. Grep those for the shorthand (and for the phone
   numbers in it — the name in the message thread is often missing from the tracker, and vice versa)
   before rebuilding anything, then append what you confirm back into the file so the next session does
   not re-derive it.
3. **GitHub, all repos, all orgs.** Loop `gh issue list` / `gh issue view 8 -R` over
   `gh repo list maxpetrusenko` AND every org from `gh api user/orgs`
   (appDevelopment-tech, agent-persona, balance-vision, ...). Issue #8 in one repo is
   unrelated to #8 in another. Search titles for topic keywords too.
4. **Fleet.** `ssh mini` (maxiclaw) — work often lives on the Mac mini, not the main Mac.
5. **GBrain / manager brain EARLY, not late.** Desktop + manager AGENTS both mandate
   brain-first lookup; run `gbrain query` during step 1, not after ten tool calls.
   When the question is literally "what do we have on X in brain", that lane IS the
   whole answer — see "Brain lookups" below.
6. **Linear CLI** only if configured; otherwise note and move on.
7. **Archives / take-home / eval dirs** (`oss/*takehome*`, `archives/`, `Gauntlet/`)
   for one-off eval material. A retired repo is not a lost one: the backup convention is
   `~/Desktop/Projects/_archives/github-repo-archive/<repo>.git.<date>.tar.gz`, and it restores the
   full working tree (recipe in `github-repo-audit-and-retirement`). A cleaned-up working directory is
   never by itself evidence that the work is gone.

## Fallback protocol when the target is genuinely absent

1. Ask via `clarify` with **3 concrete interpretations** (Desktop AGENTS.md rule),
   e.g. "GitHub issue #8 in a repo / new benchmark task at a path / a task doc
   somewhere".
2. If the user times out or defers: **preserve the material, don't guess-write it into a
   likely-wrong location.** Write a clearly-marked DRAFT spec (harness-bench home:
   `harness-bench/docs/drafts/<task-id>.md`) capturing the full diagnosis/solution,
   current state, and open questions. Do NOT overwrite an existing numbered task; a new
   task needs a new id.
3. Report: every surface searched, where the draft lives, and concrete options for wiring
   it into the real target. Never fabricate the missing fixture or code.

## Brain lookups ("any info we have on X in brain?")

This is a recall question, not an investigation. Lanes in order; stop as soon as the
answer is in hand and reply with the hits, their paths, and the gap:

1. **Normalize the term, then query.** `gbrain query "<term>"` (hybrid) or
   `gbrain search "<term>"` (keyword). Try spelling variants — shorthand arrives
   with typos (`shibary` → `shibari`). Three cheap variants beat one literal query.
2. **Grep the brain's markdown source.** `search_files(pattern='<term>',
   path='/Users/maxpetrusenko/Desktop/Projects/manager/brain')` — this repo is what
   GBrain syncs from, and the two drift in both directions (a page can exist in the
   repo and not yet in the DB, or be a planned `put` that never ran). Check both
   before reporting absence. The manager repo lives on the control-plane host and is
   not on every machine: resolve the path on the CURRENT host first, and if it is not
   there, run the lane over `ssh mini` or name it unavailable — do not read a missing
   local path as the hunt having failed.
3. **Check whether a write was authorized but never landed.**
   `manager/state/agent-control/requests/*.json` records every agent-broker command
   with `status`, `command`, `approver`, `decided_at`. An `approved`
   `gbrain put <slug>` whose page returns `page_not_found` from `gbrain get` means
   the knowledge was supposed to exist and does not — report that missing page
   explicitly instead of "no info on X".
4. **Widen one level** into the owning project dir (e.g. `manager/scripts/`) only if
   1–3 came back empty. A recall question that keeps growing after that is over-work;
   expect Max to cut it mid-run, and treat the cut as "you should have answered at
   step 1".

## Pitfalls

- Generic grep terms → venv noise. Unique symbols from the paste first.
- Treating a task number as the same task across suites — verify each candidate's content.
- Skipping GBrain until after the hunt violates manager AGENTS (brain-first).
- Writing unverified material into a live task/issue — mark drafts DRAFT, verify first.
- Giving up and asking after 2 searches when 4+ cheap lanes remain.
- Assuming `~/Desktop/Projects` is the only workspace — `~/Desktop` root holds packs too
  (anthropic-codesignal-practice, take-homes). Absence is only provable after a
  `find ~/Desktop -maxdepth 2 -iname '*task*'`.
- Leaving the DRAFT artifact behind after the real target is found — remove it with
  `trash` (and rmdir the drafts dir) so the repo stays clean; the draft is a stopgap,
  not a deliverable.
- Never shell `grep -ril` across a whole project tree (`~/Desktop/Projects`): it does
  not finish inside a 240s budget because node_modules/venv/site-packages dominate.
  Use the ripgrep-backed `search_files` scoped to ONE repo, then widen deliberately.
- A GBrain hit list is relevance-ranked, so it returns plausible-looking pages even
  when the term is absent. Weak, thematically-adjacent top hits are NOT evidence the
  term exists — confirm with the literal grep of the brain repo before reporting.
- A hit inside a regex/keyword list or site copy string is code that references the
  term, not knowledge about it (e.g. a service-intent regex listing modalities). Read
  the matching line before presenting it as "what we have in brain", and say which
  it is.
- **Token-bound short greps.** A 4-6 letter term matches inside longer words, in both
  history and working-tree searches: a pickaxe search for `ebook` hit `face**book**`
  and `isAllowedGoogle**Book**ingUrl` (13 commits "mentioned" it, one was real), and
  `-S` substring hits look identical to genuine mentions. Use a word boundary
  (`git log -S"\\b<term>\\b" --pickaxe-regex`) and read the matching line before
  naming a file as the home of a term.
- **Never conclude "it never existed" from one tree.** A stripped artifact leaves the
  repo, its CSS, its assets and its links behind in a PREVIOUS lineage; the checkout
  grep comes back clean and the conclusion is wrong. Max corrected exactly this ("no,
  on one deploy that was live there was a tantra massage ebook") — the file was in an
  older Codex release dir the whole time. Absence is only provable after the Spotlight
  lane in step 2b.
- **A shorthand naming a PROCESS (a job op, an application, a booking, a meet) is not a file.** The
  expensive mistake is burning the whole hunt on repo/task lanes while the answer sits in browser
  history and one mail thread. Run lane 2c early for those. A shorthand naming a PLACE or a
  counterparty ("the bunker", "the one from messages") is the same failure mode with lane 2d/2e.
- **Re-read the candidate threads immediately before you answer.** A counterparty reply can land while
  you are still searching — the address he is about to drive to may have arrived minutes ago. Fetch the
  last rows of every candidate chat once more before composing the reply, and say when the inbound
  message came in.
- **An address confirmed by one source is a hypothesis, and booking platforms hide the street number.**
  Cross-check a venue name against event listings, host sites and directory pages until two independent
  public sources agree, then quote the address with its source. When only the counterparty can supply it
  and they have not, ask whether to chase it (call/text) instead of substituting a similarly-named venue.
- **Report a place reference with the drive legs and the schedule conflict.** For a "give me the addresses"
  ask, each entry gets name, street address, source line, and the drive time to the next stop; when the
  stated times cannot be hit in the stated order (a leg longer than the gap between two appointments),
  say so in one line and propose the order that works. Do not pad the reply or re-ask what he already stated.
- **Don't stop at the first loosely-fitting artifact.** The first thing matching the
  remembered description can be a different object that merely shares the term; say
  which candidates exist and which one you think he means before building on it.

## Verification checklist

- [ ] Unique symbols grepped across local tree + Claude session logs.
- [ ] Task infrastructure (harness-bench / mission-control / docs tasks.md) checked.
- [ ] GitHub issues checked across user + all orgs.
- [ ] Fleet (ssh mini) checked.
- [ ] For a FILE/artifact reference: whole-disk Spotlight (`mdfind -name`, PDF content search)
      and prior agent work trees (`~/Documents/Codex/<date>/<task>/`) checked — not just the repo.
- [ ] GBrain queried early (or the manager/GBrain path resolved per host, incl. `ssh mini`).
- [ ] For a person/place/booking reference: browser history (step 2c), local message stores
      (iMessage + WhatsApp, step 2d), and any agent-written tracker for that hunt (step 2e) checked —
      and the candidate threads re-read for inbound replies just before the answer went out.
- [ ] If absent: clarify asked with 3 interpretations; on timeout, draft preserved + search trail reported.
