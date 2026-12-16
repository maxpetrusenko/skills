# X bookmark learning install/trial/skill loop

Captured from Max correction on 2026-05-12: an overnight X-bookmark learning run is not just a read/research summary. The expected loop is:

1. Read new @petrusenko_max bookmarks read-only; preserve X status URL and resolved source URL.
2. Source-first classify each actionable item:
   - tool/framework/repo/package
   - Hermes/GBrain/agent workflow pattern
   - social-only claim / unsafe install / non-tool content
3. For tool/framework/repo/agent candidates, do the safest meaningful trial, not just commentary:
   - Level 0: metadata/README/package/static source inspection
   - Level 1: sandbox install or `--help`/`--version` when safe
   - Level 2: tiny disposable task only when no real credentials, services, public surfaces, or production repos are involved
   - Level 3: only with explicit approval; browser/model/network trials using disposable local targets and empty profiles.
4. If no install/trial is safe, report the concrete blocker: global app install, TCC, Docker/DB service, dirty local checkout, credentials, public service, anti-bot/evasion, spend-capable tool, opaque binary, etc.
5. Rate every actionable tool/repo/agent/pattern, even low-quality or skipped ones. Use 1-10 integer fields:
   - `quality`: does it work and look maintained?
   - `usefulness_to_max`: does it improve Max/Hermes workflows?
   - `installability`: can we safely get it running in a sandbox?
   - `safety`: low credential/system/public-surface risk?
   - `momentum`: recent activity/adoption/operator chatter?
   - `overall`: weighted recommendation, not an average if safety blocks adoption.
   Verdict must be one of: `keep`, `try_more`, `watch`, `approval_needed`, `avoid`.
   Compare against known alternatives when possible, e.g. Codex/Claude Code/opencode/aider, Playwright MCP/Stagehand/browser-use/Scrapling, Hermes/gbrain/gstack.
6. Convert proven learning into durable skills, preferably by patching the owning umbrella skill or adding a reference file. Do not leave only a report when the finding changes future behavior.
7. Write each item to a durable evaluation ledger: `~/.hermes/state/x-bookmark-learning/evaluations.jsonl` with source URLs, trial level, commands, ratings, verdict, comparison, and skill/brain/wiki paths changed.
8. Morning summaries must show the conversion funnel clearly:
   - reviewed
   - safe trials attempted/completed
   - ratings/verdicts for every tool/repo/agent/pattern
   - keep/use recommendations
   - low-quality/avoid items with comparison reason
   - skills/manager/brain/wiki updated
   - skipped/blockers and why

Boundary: this is still read-only for X. No posts/likes/follows/DMs/bookmark mutations. No global installs, shell rc edits, launch agents, public services, production repo writes, real browser profiles, SSH/cloud/payment/ad credentials, or `curl | sh` unless Max explicitly approves a daytime install.
