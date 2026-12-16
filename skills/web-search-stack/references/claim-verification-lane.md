# Claim-Verification Lane (official + independent sources)

Validated 2026-08-14 on a Medium-article research pipeline (LANE 1 of 3, "Hermes Analyst 10x Better" X long-form article). The lane verifies a list of article claims against **official/primary sources** (vendor docs, GitHub releases, org X accounts, vendor blogs) AND **independent expert/reporting sources** (tech press, newsletters, balanced coverage). Sibling lanes covered community discovery (see `community-discovery-lane.md`) and adversarial review.

## Lane brief (what the parent delegate asks for)

- Inspect **≥8 unique external sources**: ≥5 official/primary + ≥3 independent (this run: 17 total, 11 official + 6 independent).
- Open pages, don't rely on snippets. If an official page is inaccessible, record the access blocker explicitly.
- For each source record: canonical URL, title, publisher, date, source class, what it establishes, limitations.
- Classify each claim as `verified_fact / firsthand_account / inference / disputed / speculation / unsupported`, with supporting source IDs or explicit "not found in lane".
- Write TWO files: `<article>/research/lane<N>-manifest.md` (source table + claim classification) and `lane<N>-notes.md` (per-source notes, access notes, blockers). Write deliverable files FIRST, then the JSON summary (context-cap recovery, see main SKILL.md).
- Return a machine-validated JSON summary:
  `{"sources_inspected": N, "official_count": N, "independent_count": N, "claim_verdicts": {"1": "verified_fact", ...}, "blockers": []}`

## Source table columns (manifest)

`| ID | URL (canonical) | Title | Publisher | Date | Class | What it establishes | Limitations |`

- Assign stable IDs S1..Sn; claim rows cite them (`S4, S8, S12`).
- `Class` = `official/primary` or `independent`. Note vendor-primary nuance (e.g. OpenRouter's own blog is primary for "OpenRouter launched Fusion", but a *vendor benchmark*).
- Date: prefer exact publish date; for live docs use "live (indexed <date>)" and pin ship dates from release notes instead (docs are cumulative).

## Verdict taxonomy (claim classification)

| Verdict | Meaning |
|---|---|
| verified_fact | established by official/primary and/or multiple independent sources |
| firsthand_account | author's personal experience; plausible, partially corroborated; no independent confirmation |
| inference | reasonable derivation, not directly stated by any source |
| disputed | sources conflict |
| speculation | no evidentiary basis found |
| unsupported | contradicted or absent |

## Worked recipe (this session, all 200s)

1. **Search**: `search.sh '{"query": "<claim keyword>", "max_results": 6}'` per claim cluster (Windows client, Desktop app, profiles, delegation, Stripe, Telegram rich, backup/import, Fable ban, OpenRouter Fusion, conference). Brave worked for all; no DDG fallback needed.
2. **Batch extract**: bash loop over `URL|outfile` pairs, `timeout 90 scrapling extract stealthy-fetch "$url" "$f" --ai-targeted`, log `OK <f> <bytes> / FAIL` per URL. ~17 URLs in ~5 batched calls. Keep raw files in `/tmp/lane1/`.
3. **Grep for evidence**: `grep -n -i "<keyword>" <file> | head` per claim, then `sed -n` windows around hits. Extract exact quotable sentences (e.g. release-note headline text, X post body).
4. **Pin dates from release notes, not doc pages**: GitHub releases list (`v0.16.0 (2026.6.5) — The Surface Release`) is the authoritative ship date; docs pages are live/cumulative. Check each claim against the article's stated window ("in the past 2 weeks").
5. **X posts as primary sources**: `scrapling extract stealthy-fetch https://x.com/<handle>/status/<id> out.md --ai-targeted` returns full post text, exact timestamp (`6:23 PM · Jun 15, 2026`), view counts, AND reply-thread content (which can list concrete feature names — e.g. Stripe skills `stripe-link-cli`, `mpp-agent`, `stripe-projects`). Org's own X post is primary evidence even when no press covered it.

## Pitfalls hit this session

- **Vendor benchmarks ≠ independent verification**: OpenRouter's DRACO numbers verify the *product and claim exist*, but "Fable 5-level intelligence" parity is vendor-attributed and contested (Decrypt quoted skeptics: bad coding, poor tool calling, no transparency). Manifest must flag the attribution caveat and tell the writer to attribute, not state as fact. Also note panel composition nuance (budget panel was NOT all open models — Gemini 3 Flash is proprietary).
- **Split composite claims**: claim "SuperAI conference attended by 0xJeff" = conference (verified_fact via PR Newswire: Marina Bay Sands, Singapore, 10–11 Jun 2026, 10,000+ attendees) + attendance (firsthand_account — no independent confirmation). Report both halves; verdict on the combined claim = the weaker half with a note.
- **Article's R/R framing is opinion**: "Fable 5 ban" event is verified_fact (Jun 12 2026, U.S. Commerce Dept export-control directive → Anthropic suspended Fable 5/Mythos 5 for foreign nationals, per Decrypt + Medium), but the article's "better R/R" is the author's inference — mark it as such.
- **Timeline tension**: feature formally tagged in a release dated AFTER the article (v0.17.0 Jun 19 vs article Jun 16) — note "feature in rollout window pre-tag" rather than calling the claim wrong.
- **PRNewswire boilerplate**: substance buried ~2-3k chars in (anchor-grep past nav: `raw.find('SINGAPORE')`), and the page embeds multiple related releases (sold-out follow-up) — read the right block.
- **GitHub releases page is huge** (~196KB via stealthy-fetch) — grep the section for the target release (`awk '/v0.16.0/,/v0.15.2/'`), don't read linearly.

## JSON summary contract notes

- `claim_verdicts` keys are STRING numbers ("1".."11") matching the claim list from the brief.
- `blockers`: array of strings; empty `[]` when everything fetched. Record explicit access blockers (e.g. `linkedin_access_blocked`) per community-discovery conventions.
- Output the JSON as the FINAL response with no prose around it (parent validates against a schema).

## Example output shape (this session)

- 17 sources: S1–S11 official (docs: desktop/windows-native/profiles/delegation/telegram/cli-commands; GitHub releases; 2 Nous X posts; OpenRouter blog), S12–S17 independent (TechTimes, AlphaSignal, Decrypt, MarkTechPost, PR Newswire, Medium essay).
- Verdicts: claims 1–9 verified_fact; claim 10 verified_fact (product+benchmark, vendor-attribution caveat); claim 11 verified_fact (conference) + firsthand (attendance).
