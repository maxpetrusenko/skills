# Worked Case: "Best PM Tools for Solo Founders in 2026" (verified 2026-08-05)

STORM draft path: `deep-research-test-results/multi-topic-2026-08-05/pm-tools/Best_project_management_tools_for_solo_founders_in_2026:_pricing,_features,_comparison/storm_gen_article.txt`
Verified artifact: `.../pm-tools/VERIFIED-pm-tools-2026.md`

## What the draft actually contained (all garbage)

The 223-line draft, despite its title, contained **zero actual project management tools**.
Its "comparison matrix" listed:
- **Microsoft Project** — only real PM tool, but no price given, no free tier, enterprise complexity
- **Top Hat** — educational engagement platform (NOT PM software)
- **SoLo** — peer-lending app, **DEAD**: `solo.com` and `www.solo.com` both fail DNS
  (`net::ERR_NAME_NOT_RESOLVED`)
- **Solo Stove** — outdoor fire-pit product brand (NOT software at all)
- **MOST** — Missouri's 529 education savings plan (NOT a tool)
- **FreeStuff / CrazyGames / Poki / Best Buy** — deal aggregators, game sites, retailer

Verdict: draft scored **1/10**. Zero real tools, zero verified prices, zero free-tier
info, listed a dead domain as active, and hallucinated category membership wholesale.

## Verified prices found (official pages, 2026-08-05)

| Tool | Price | Free tier |
|---|---|---|
| Trello | $0 / $5 / $10 / $17.50 per user/mo | 10 boards, 10 collaborators, 250 command runs/mo |
| Notion | $0 / $10 / $20 | unlimited pages for individuals; limited for 2+ members |
| Linear | $0 / $10 / $16 | unlimited members, 2 teams, 250 issues |
| Todoist | $0 / $5 / $8 | 5 personal projects, 3 filters |
| ClickUp | $0 (Brain AI $9, Everything AI $28) | unlimited tasks, 60MB storage, unlimited members |
| Asana | $0 / $10.99 / $24.99 | Personal free, unlimited tasks |
| Basecamp | $0 (1 project) / $15/user / $299 flat | 1 project, 1GB, 20 users; Basecamp 5 shipped |

## Disqualification examples (verbatim patterns that worked)

- **Dead domain**: `browser_navigate` → `net::ERR_NAME_NOT_RESOLVED` at `https://solo.com/`
  — quoted the exact error as evidence.
- **Wrong category**: "Top Hat is an educational course engagement platform (polls,
  quizzes, interactive textbooks) — alive, not a PM tool."
- **Alive but unsuitable for the target audience**: Microsoft Project disqualified from a
  "solo founders" ranking for no free tier + enterprise complexity, even though alive.

## Scorecard structure used

Dimensions scored 0-10 for both raw draft and verified result: actual tools listed,
pricing accuracy, free-tier accuracy, alive/dead verification, tool classification,
solo-founder relevance, ranking quality. Raw draft overall 1/10; verified result 9/10.

## Tooling notes from this run

- `~/.hermes/scripts/search.sh` did not exist on this machine; direct `browser_navigate`
  to known official `/pricing` URLs was the reliable path.
- scrapling MCP became unreachable mid-run (`MCP server 'scrapling' is unreachable after 3
  consecutive failures`) — switched to browser tools; the fallback worked.
- Microsoft.com Project pricing pages ALL returned 404 (site reorganization) while the
  product still exists — did NOT declare Project dead; marked its price UNVERIFIED and
  told the user to check the 365 admin portal/reseller.
