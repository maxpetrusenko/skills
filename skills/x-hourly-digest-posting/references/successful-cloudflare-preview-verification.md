# Successful digest-to-X post with preview verification (2026-04-29)

Context: hourly AI digest posting job selected the first fresh candidate from `/Users/maxsmacmini/.hermes/cron/output/3946ba7da037/2026-04-29_18-01-37.md`.

Candidate:
- Title: `Agents can now create Cloudflare accounts, buy domains, and deploy`
- Source: Cloudflare AI / official Cloudflare blog
- Canonical URL: `https://blog.cloudflare.com/agents-stripe-projects/`
- Dedupe key: `aidigest:2026-04-29_18-01-37:cloudflare ai:agents can now create cloudflare accounts buy domains and deploy`

Verification path that worked:
1. Browser-opened the official Cloudflare blog URL.
2. Inspected page metadata with browser console:
   - `canonical`: `https://blog.cloudflare.com/agents-stripe-projects/`
   - `og:title`: `Agents can now create Cloudflare accounts, buy domains, and deploy`
   - `og:image`: `https://cf-assets.www.cloudflare.com/.../BLOG-3288-OG.png`
   - `twitter:card`: `summary_large_image`
   - `twitter:image`: same Cloudflare OG image
3. Drafted a <280 char post with exactly one URL on its own final line.
4. Ran required dedupe check:
   ```bash
   python3 ~/.hermes/scripts/x_post_dedupe.py check \
     --kind ai_digest \
     --dedupe-key 'aidigest:2026-04-29_18-01-37:cloudflare ai:agents can now create cloudflare accounts buy domains and deploy' \
     --post-text "$TEXT"
   ```
   Result: `allowed: true`.
5. Recorded `status=attempted`, then posted with:
   ```bash
   python3 ~/.hermes/scripts/x_bird_post.py --text "$TEXT"
   ```
   Result: `ok: true`, URL `https://x.com/i/status/2049623935726108694`.
6. Recorded `status=posted` in `x_post_dedupe.jsonl`.
7. Opened the returned X status URL in browser and verified the live post article showed:
   - intended account/text
   - `blog.cloudflare.com` source card
   - title `Agents can now create Cloudflare accounts, buy domains, and deploy`
   - `From blog.cloudflare.com`
8. Re-ran `x_post_dedupe.py check` once after recording; it returned nonzero exit code 2 with JSON `allowed: false` / `dedupe_key_seen_recently`, confirming future runs will skip.

Operational lesson:
- For successful posts, don't stop at `x_bird_post.py ok=true`; browser-open the returned status URL when feasible and confirm the preview/source card exists. It catches link/unfurl regressions without needing extra X API plumbing.
- Exit code 2 from the post-recording dedupe re-check is expected when the JSON reason is `dedupe_key_seen_recently`.
