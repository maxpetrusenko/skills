# Referral + homepage copy passes — deploy contract, image verification, Unsplash extraction (2026-08-16)

Session: /referral rewrite + homepage copy pass, both shipped to production via background deploy agents. Covers the reusable contract and the two traps hit.

## Background-deploy agent contract (marketing site, works for any `site/**` change)

Max's standing instruction: deploys run in a BACKGROUND AGENT, never blocking the main thread. Contract proven twice (referral d8607f5, homepage f6ad5f1):

1. `git status --short` first — confirm the ONLY modified tracked file is your target. Repo has permanent untracked scratch dirs (Tantra/, assets/, docs/, .tmp/, scripts/) — ignore.
2. `git add <exact file>` ONLY. NEVER `git add -A`.
3. Conventional commit, e.g. `feat(site): ...`.
4. `git push origin main` → CI auto-deploy (publish-site.yml: validate-site.py sitemap gate → Cloudflare Pages → IndexNow).
5. `gh run list --workflow=publish-site.yml --limit 3`, then `gh run watch <run-id> --exit-status`.
6. Wait ~30s (CF edge lag), then live-verify with curl greps:
   - new marker `grep -c "<new headline>"` >= 1
   - old marker `grep -c "<old headline>"` == 0
   - custom domain can lag ~30s; fallback = direct deployment URL from run logs.
7. `git show --stat HEAD` = your file only; re-check `git status --short`.

Pass an `output_schema` to the delegate so the result is structured (commit_sha, ci_run_url, ci_status, live greps). Both agents returned clean structured reports.

**Concurrent-workstream pitfall**: another process modified `docs/evals/golden.json` mid-deploy (eval pipeline). Instruct the agent to leave foreign-modified tracked files byte-for-byte untouched and to verify its commit contains only its file. Do NOT commit or revert them.

## "i call it not deployed" — the user evaluates visually, not via greps

Max reported "i see skateboard still / i call it not deployed" even though the copy greps passed. Root cause: the hero image WAS unchanged — because it was never swapped, and I had repeated the file's alt text ("traditional tea ceremony") as ground truth instead of checking the actual pixels. The image was literally two skateboards.

Rules:
- When the user says "not deployed" and points at a VISIBLE element (image), do not dismiss with "copy is live". Verify the copy greps AND name the unchanged element with its true status.
- NEVER repeat an existing Unsplash alt text as a description of the image — alt text can be a previous worker's hallucination. Download the JPEG and vision-verify before describing, keeping, or swapping. (This extends the existing "never trust a subagent's alt" rule to "never trust existing alt in the file either".)
- A wrong image is a real defect, not a deploy failure. Fix the image, don't argue deployment.

## Unsplash candidate extraction — CURRENT page structure (verified 2026-08-16)

The runbook's older recipe (`css_selector=figure` + `itemprop="copyrightNotice"`) is STALE on current Unsplash:

- `figure` elements exist but carry `itemprop="image"`, NOT copyrightNotice; photos are `<img>` tags, not figure contents.
- scrapling API no longer has `css_first` (AttributeError: 'Selector' object has no attribute 'css_first') — use `page.css(...)` and index.
- `python3 -m scrapling` has no `__main__` — import directly: `from scrapling import StealthyFetcher; page = StealthyFetcher.fetch(url, network_idle=True)`.
- Working extraction: iterate `page.css("img")`, keep src containing `photo-` or `premium_photo-` but NOT `profile-`, strip query params, dedupe.
- CREDITS: in DOM order each photo `<img>` is immediately preceded by the author's avatar `<img>` (src `profile-*`, alt "Go to <Author>'s profile"). Map photo → author that way. (avatar→photo pairing confirmed for all candidates; e.g. photo-1741522509438 → Massage a Domicile, photo-1645005512788 → Kateryna Hliznitsova.)
- BOT-WALL: after ~4–6 search fetches, unsplash 401s/403s search pages; `/napi/search/photos` returns 307; gstack browse real browser also 403s. Pace the fetches (one pass, all queries in one script), and if walled, wait ~20s and retry once — or extract credits from an already-saved page dump.

## Vision-verify candidates — Gemini short-prompt truncation

- Use `GOOGLE_AI_API_KEY` from `~/Desktop/Projects/medium-automation/.env` (worked 2026-08-16; OpenAI key 401, Anthropic no credit per skill).
- PITFALL: JSON-format prompts at `maxOutputTokens` <= 150 return `{"scene":"` then finishReason MAX_TOKENS — nearly empty, useless. For short verifies use PLAIN-TEXT line format (`SCENE: ... SEXUALIZED: yes/no TEXT: NONE/... SKATEBOARD: yes/no`) with `maxOutputTokens` 1024, retry once on MAX_TOKENS. Full JSON at 400 tokens worked for some images but flaked on others.
- Gate used: scene match, skateboard present?, sexualized (explicit nudity/lingerie/erotic posing; bare back in massage context = false), readable text (tattoo text = deprioritize), watermark. 5 of 6 candidates passed; the Toa Heftiba shot failed on visible tattoo text.

## Copy-pass workflow (Max's preference, this session)

- He pastes an external reviewer's audit → verify every claim against the actual source before agreeing (all 10 referral + homepage claims checked out).
- Deliver a section-by-section spec with EXACT replacement copy + layout, reusing existing CSS classes; flag tradeoffs (H1 SEO vs brand).
- On approval, implement his adjustments VERBATIM (he edited specific card copy, kept the brand H1 despite SEO tradeoff, limited nervous-system trims to exactly two replacements, kept "Nervous system reset" as a session name).
- Local render QA before deploy: python http.server 8099 + gstack browse (`browse/dist/browse`) — `viewport 390x844` for mobile, `js(...)` overflow/card-height checks, screenshots saved to /tmp.
- Deploy via background agent (contract above).
- Keep separate slices: nav restructure and typography are their own future PRs — his stated priority order: referral deploy → homepage copy pass → visual QA → nav architecture → typography/art direction.
