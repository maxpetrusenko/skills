---
name: website-build-and-edit
description: Use when building, editing or deploying a Max website. Router to the site contract plus the honest-gate checklist.
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [devops, website, deploy, ci-gate, structured-data, cloudflare-pages, coolify, github-pages]
    related_skills: [public-web-property-ops, cloudflare-pages-static-launch, self-hosted-deploy-ops, seo-geo-discovery-audit, structured-data-ci-gate, maxpetrusenko-site, tantrastudio-project]
---

# Website build and edit

## Trigger

Use when developing, editing, deploying, or verifying any Max-owned website, including a brand-new property with no runbook yet. Also use when a gate or check reports **green** and you need to know whether it actually measured anything.

This is a router. The full contract lives at:

`/Users/maxpetrusenko/Desktop/Projects/manager/brain/shared/ops/website-development-handbook.md`

Read it before the first commit on a new site, before deploying, and before claiming anything shipped. Site specifics stay in the per-site skills. The handbook holds what applies to every property, including the full "does this gate lie?" checklist.

## Day-1 gate checklist for any new site

1. Pick the platform before writing code, because it decides the branch trap and the deploy command. A static marketing site defaults to Cloudflare Pages. Next.js defaults to Cloudflare Pages via `@cloudflare/next-on-pages`. Anything needing a long-running server goes to Coolify on Contabo.
2. Check the domain with RDAP, not `whois`. `whois` returns the TLD registry object for new gTLDs and reads like an available domain.
3. Wire CI gates in the first commit: the structured-data gate from the plan, a parse-level SEO gate, and the site's own validators. Vendor the structured-data files from the manager orchestrator, never hand-copy — and verify the orchestrator's own jobs are tracked and known to run before trusting them as the source, because they can be untracked and never have executed.
4. Ship real `robots.txt`, `sitemap.xml` and `llms.txt` files. On Cloudflare Pages a missing discovery file returns 200 HTML from the SPA fallback, which a crawler reads as valid.
5. One canonical host, the other 301s to it. No schema URL points at the redirecting host.
6. Favicon and og:image are raster. Google ignores SVG favicons and anything under 48px. og:image is a 1200x630 PNG.
7. Analytics at launch. Cloudflare Web Analytics is cookieless and needs no consent banner. GA4 stays behind an env flag, and with the flag off the layer no-ops silently.
8. Capture the baseline **after the fixes, from a clean tree, on the surface the gate reads**, commit it, and run the first CI pass in `--report-only`. Never capture from a partially-fixed working tree — that blesses the pre-fix state, and a value-only fix is invisible to a shape digest.

## Does this gate lie? — run this on every new gate

The 10-item version with the measured evidence and the exact assertion is in the handbook. The compressed form, to check before you claim a gate works:

1. **A check that verifies nothing must never be green.** Assert a non-zero measured count (`routes_checked > 0`, surface file count in range) or exit 2. `sampled 0 of 0`, `routes_checked=0`, `skipped: no credential`, a missing policy file skipping the step, and `--allow-missing` with no token all exited 0 in this round. Bank no `|| true`, no `continue-on-error` on a blocking job.
2. **A committed wiring is not a running gate.** Prove execution with a real CI run ID and the gate's own output line, never with a green branch. A workflow that triggers only on push-to-`main` proves nothing from a branch push.
3. **Strictness must never have an invisible default.** A missing strictness key exits 2. Extra TOML tables stay **last** — inserting `[hosts]` above `report_only` moved the key and flipped report-only to exit 1.
4. **The extractor decides whether findings are real.** Strip HTML comments before extracting (a raw-HTML regex produced a retracted "live fake-review markup" headline). Accept `application/ld+json; charset=utf-8`. A placeholder scan is word-boundary, not substring.
5. **Allowlists are a decision log, not config.** Every entry records what it exempts, the measured count it suppresses, the reason and a date, and is re-read each release.
6. **A baseline is an oracle.** Captured from a buggy tree it blesses the bug. Spot-check ~5 records per release by hand.
7. **Artifact fidelity extends to the hostname.** Assert hostname → expected canonical, brand and origin. A repo file with no live counterpart is a finding.
8. **Build-surface fidelity.** `npm run build` does **not** write `.vercel/output` for Next.js on Cloudflare Pages — `npm run pages:build` does. Assert the surface exists and its route count is in the expected range before the gate reads it.
9. **Band design.** A rule that fires 1,260 warnings will not be read. A band must be one a human would act on.
10. **Policy is data with a source and a date.** Every entry needs `source_url` and `last_verified`, checked by a staleness job.

## The gate you wrote is the likeliest one to lie

Before trusting a check you just authored, delete the thing it guards and confirm it fails. Two real cases:

- **A substring test over a whole file is satisfied by its own comment.** A check asserting each `.html`
  form is collapsed by a redirect rule substring-matched the entire `_redirects` file, so a *comment*
  mentioning the path kept it green on a tree where the actual rule had been deleted. Parse the rules
  (`line.split()[0] == f"/{name}"`), never the raw file.
- **A structural check must run on the built tree, not on the generator's intent.** Nested-block-in-heading,
  one-`h1`, one-canonical and placeholder scans cost nothing over rendered output and catch the class of
  defect that renders broken while every source-level gate stays green.

## Deploy and verify by host

The full matrix, with the branch trap and the exact verification command for each, is in the handbook. Four rules hold everywhere:

- A deploy from a non-production branch succeeds and prints success while landing on a preview alias. Read the recorded Environment and Branch before calling it production.
- Commit before deploying. An uncommitted edit reaches production while the deployment record keeps the pre-edit HEAD, and the next deploy from origin rolls it back.
- Verify the custom domain by curling for a marker only the new build contains. A green tool call and a deploy report are not proof.
- Push the production branch to origin after deploying. The deploy moves the local ref only.

## Edit-existing-site loop

1. `git fetch origin`, then ancestry-check with `git merge-base --is-ancestor <good-commit> origin/main`. Remote main can be reset, so never assume content changed.
2. Work on an isolated branch cut from clean `origin/main`. Never stage a file that carries another lane's edits.
3. When the tree is too dirty to switch branches, ship through a worktree at `~/Desktop/Projects/.worktrees/<lane>` created ON `main`, never on `origin/main`. Creating it from the remote ref yields a detached HEAD, so the platform treats it as non-production.
4. Commit before the deploy, deploy from the production branch, verify live by marker, push main to origin, then update the brain page and the log.

## Never ship

- Placeholder text in markup or copy: `TODO`, `TBD`, `YYYY-MM-DD`, `Replace with`, `First name`. The scan is word-boundary, not substring.
- Fabricated reviews, ratings or testimonials. Self-serving Organization ratings are ineligible for star review snippets and are a manual-action risk.
- A page that exists in the repo but was never committed. CI deploys the committed tree.
- An asset a page references that is not committed to `origin/main` before the deploy that references it.
- A page no workflow deploys, presented as shipped. If the hostname serves something else, that is a finding.
- An SVG favicon or an SVG og:image.
- A noindex page wired into the navigation or the sitemap.
- Secrets, tokens or `.env` files in the tree.
- A deploy on a preview alias reported as production.

## Never block a deploy on policy

The structured-data exit-code contract is exact: 0 means no error-band findings, 1 means at least one error-band finding, 2 means the validator or config broke (including a missing strictness key, a missing surface, or a zero measured count). No workflow special-cases exit 2 and no step is wrapped in `|| true`. Policy findings never block, because policy is data in `sd-policy.toml`.

## Open the right runbook

| Property or lane | Open |
|---|---|
| `maxpetrusenko.com` | skill `maxpetrusenko-site` |
| `tantrastudio.app`, `app.tantrastudio.app` | skill `tantrastudio-project` |
| Adding or debugging a JSON-LD check in CI | skill `structured-data-ci-gate` |
| Cross-layer audit of any live public property | skill `public-web-property-ops` |
| robots, sitemap, llms.txt, metadata audit | skill `seo-geo-discovery-audit` |
| Static site launch or rebind on Cloudflare Pages | skill `cloudflare-pages-static-launch` |
| Coolify, Docker, pnpm builds, domains, env | skill `self-hosted-deploy-ops` |
| Structured-data checklist and contract (full) | `manager/brain/shared/ops/website-development-handbook.md` |
| Structured-data status and corrected findings | `manager/brain/shared/ops/structured-data-ci-gate.md` |
