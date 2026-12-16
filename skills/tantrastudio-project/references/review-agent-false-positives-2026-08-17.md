# Review agents produce false positives — orchestrator must verify every blocker (2026-08-17)

Proven during the TantraStudio conversion-lane waves: per-wave READ-ONLY review agents returned BLOCKED verdicts that were mostly wrong. The orchestrator's job is NOT to rubber-stamp a review verdict — it is to independently verify each claimed blocker with direct evidence before deciding. Pattern and outcomes below.

## Wave 2 review: 4 blockers, 0 real

| Claimed blocker | Reality | Verdict |
|---|---|---|
| `node tests/concierge.test.mjs` fails | Shell env had `.env.local` sourced → store connected to PRODUCTION Supabase state + real DEEPSEEK key; fake-key test got a real LLM reply. Clean env (`env -i PATH="$PATH" HOME="$HOME" node tests/...`) → ALL PASSED. | FALSE — env pollution |
| `server.js` + `src/store.js` dirty | `git status --short -- <files>` showed clean. | FALSE |
| Browser runtime unverified (browser-use failed to start) | Tooling failure in the reviewer's environment, not a code issue. Orchestrator verified with the gstack browse binary (`$B goto/js`) — CTA click opens chat panel, no navigation. | TOOL ISSUE |
| analytics.js forwards raw chat `text` | The `text` property in analytics.js is CTA LINK LABELS (`a.textContent` from clicked links), never chat message content; chat events carry only `{chars, messageIndex}` (Wave 1 runtime-proven). | FALSE POSITIVE |

The REAL bug that wave surfaced was found by the orchestrator's own live probes (sequential chat POSTs → fallback → max_tokens reasoning starvation), NOT by the review agent.

## Wave 3 review: 3 blockers, 1 real

| Claimed blocker | Reality | Verdict |
|---|---|---|
| `See how the referral service works` still a `.btn.primary` | File read showed an inline text link — reviewer read a stale copy / wrong location. | FALSE |
| JSON-LD trailing comma in WebSite block | REAL — Wave 2's SearchAction deletion left `"url": "...",` before `}`. Fixed (0749d5f). | REAL — the one catch |
| Contextual CTA not discoverable in runtime DOM | CTA present in file; reviewer's browse session served a STALE page. Cache-bust (`?cachebust=1`) → anchor present, click opens chat. | FALSE — stale browser session |

## The durable protocol

1. **Treat a review BLOCKED as a claim list, not a verdict.** Independently verify each blocker: run the failing command yourself (clean env), check git status on the exact files, grep the actual file for the contested element, re-test at runtime with the tool that works in YOUR environment.
2. **Fresh-browser rule**: a browse session can serve a stale page after deploys — cache-bust with a query param (`?cachebust=1`) or `goto` again before trusting "element not found".
3. **Clean-env rule for node tests on this repo**: `env -i PATH="$PATH" HOME="$HOME" node tests/concierge.test.mjs`. Sourced `.env.local` pollutes both store (prod Supabase rows) and config (real keys).
4. **A review agent's own tool failure is not a product failure** — if its browser/CLI broke, verify the claim with the working tool yourself rather than inheriting "unverified".
5. **Do still thank the review for real catches** — the JSON-LD trailing comma was a genuine regression the review layer exists to find; a 30% true-positive rate on blockers is worth it when each false positive takes 2 minutes to dismiss.

## Cross-reference
- Env-pollution pitfall also documented in SKILL.md "Test standard" section.
- Wave protocol + implementation/review agent contracts: `references/conversion-lane-waves-2026-08-17.md`.
