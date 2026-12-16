# Route Removal, Identity Severance, and the Structured-Data Gate

Depth for the "TANTRA SECTION IS GONE" section of SKILL.md. Applies to ANY route removal on this
repo, not just that one: the mechanics below are what a deletion costs.

## 1. Establish the repo of record first

Two directories look like the site:

- `~/Desktop/Projects/maxpetrusenko.com` — a real git repo (remote
  `appDevelopment-tech/maxpetrusenko.com`, default branch `main`, Next.js app under `nextjs/`).
  This is the live one.
- `~/Desktop/Projects/maxpetrusenko.com-public` — an OLDER source snapshot with no `.git` at any
  level. Editing it changes nothing.

Do not trust the directory name. Prove which tree serves the live site by string-matching live copy
against both sources: `curl -s https://maxpetrusenko.com/somatic | grep -o '<a distinctive phrase>'`
then grep both trees for it. Only the tree containing the live string is the one to change. Work on a
dedicated branch in a worktree off `origin/main` so the repo's own uncommitted WIP is never
disturbed.

## 2. Remove the routes and sever the link

1. `git rm` the route trees (`nextjs/app/<section>/**`), then strip the SECTION's links from home,
the nav config, `/about`, `/identity`, `/links`, `/blog/topics`, the policies, the CMS fixtures
(`lib/cms/articles.ts`, `projects.ts`, `testimonials.ts`, `article-backlog.ts` — the backlog can
GENERATE routes, so a topic entry there produces a whole family), the concierge context, the JSON-LD
generators, and the agent-text files (`public/.ai.txt`, `llm.txt`, `llms.txt`).
2. **410, not 301, not 404.** Implement it in `nextjs/middleware.ts` following the file's existing
gone-path precedent: a `GONE_EXACT_PATHS` set plus `GONE_PATH_PREFIXES` for generated slugs, checked
FIRST — before the bare-host/www and HTTPS redirects — returning `status: 410` with
`X-Robots-Tag: noindex, nofollow`. Redirecting would publish a machine-visible edge between the two
identities and keep the old URL indexed; 404 invites re-indexing churn.
3. Remove the now-dead redirects from `next.config.ts` (they would 301 into the 410s) and update any
route list the predeploy scan checks.
4. Verify with a REAL server, not by reading middleware: `next build` then `next start`, then curl the
matrix — every removed path 410, and the surviving sections 200. Include settings, nav, and any page
that merely MENTIONED the removed section.

## 3. The structured-data gate reacts in TWO directions

`sd-check.py` is driven by `.github/workflows/seo-indexing-gate.yml`, and the job is a required status
check (`Local build SEO check (pre-deploy)`). A deletion produces two error classes at once:

- `[E] shape-digest` on every page you EDITED — the baseline remembers the old markup shape. Count in
the hundreds is normal after a content sweep.
- `[E] coverage  baseline route produced no extraction in this run` for every route you DELETED.

Fix order (skipping a step fails the next one):

1. Build the output the gate reads:
   `cd nextjs && npm run pages:build`. A worktree usually has no `node_modules`; symlink the main
   repo's after confirming `package-lock.json` is identical (`shasum -a 256`) —
   `ln -s <main-repo>/nextjs/node_modules nextjs/node_modules`.
2. `python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml --update-baseline`.
   This blesses whatever state it sees, so read the fixture diff afterwards.
3. `--update-baseline` does NOT delete baselines for routes that no longer render. `git rm` the
   baseline files under `tests/fixtures/sd-baseline/<site>/` for the removed routes.
4. That flip-flops the error to `coverage-manifest route has no baseline entry`, because
   `tests/fixtures/sd-coverage/<site>-routes.xml` is a SITEMAP fixture listing expected routes by
   `<loc>`. Remove the same routes' `<url>` blocks there (the count tells you if you got them all).
5. Clear stale exclusions: a route in `sd-gate.toml`'s `markup_optional` (or a comment naming it) that
   no longer exists is a lie in the config — empty it in the same commit.
6. Re-run until `sd-check: OK -> error=0`, then run the rest of the pre-push set (see SKILL.md
   verification section) and expect `web-seo-check` PASS with zero errors.

## 4. Deploy — a push here does NOT deploy

This project has no push-triggered Pages build: after a push, `wrangler pages deployment list
--project-name=maxpetrusenko-nextjs` shows NO new row, and the newest Source commit stays old. The
in-repo fallback workflow is `workflow_dispatch`-only. Deploy the verified build directly, from the
repo root so `functions/` bundles:

```
CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0 \
  npx --yes wrangler@latest pages deploy nextjs/.vercel/output/static \
  --project-name=maxpetrusenko-nextjs --branch=main
```

The account id is mandatory (the CF token sees two accounts and wrangler aborts in non-interactive
mode), and `--branch=main` is what makes it Production rather than a preview alias. 

Two traps: the upload ships whatever is in `.vercel/output/static`, so REBUILD after your change (a
stale output uploads the old site and still prints "Deployment complete"), and commit the work on the
branch first — a manual upload leaves the deployment untied to a commit, so the next CI deploy can
roll the content back if the commit never landed.

Verify on the custom domain, not the pages.dev URL: removed paths 410, and `/`, `/somatic`,
`/somatic/modalities`, `/blog`, `/about`, `/tech` all 200 with no removed-section links in the nav.

## 5. Migration provenance trap

Rewritten drafts destined for the other site must not carry provenance that names THIS host. A
`source_url: https://maxpetrusenko.com/...` line in frontmatter re-creates the connection the removal
existed to sever — strip provenance before anything is pasted into the other site's CMS, and keep the
migration manifest outside that site's repo.

## 6. Retiring a hostname (and the directory behind it)

Removing a ROUTE and retiring a HOST are different jobs, and the second is the one that leaves
leftovers. Order of work:

1. **Establish the disposition from DNS, not from a note in a doc.** Three surfaces are independent
and can disagree — the DNS record, the Pages project, and a redirect. Check all three and say which
is which:

```
dig +short A <host> @1.1.1.1 ; dig <host> @1.1.1.1 | grep -o 'status: [A-Z]*'
dig +short A <host> @8.8.8.8                                   # a single resolver can lie
curl -s -o /dev/null -w '%{http_code} %{redirect_url}' https://<host>/
CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0 npx --yes wrangler@latest pages project list
```

"Removed" and "301'd" look identical in prose and completely different in DNS, so never report a
disposition you measured on one surface as the host's whole state.

2. **A directory no workflow deploys is still a liability, not dead weight.** `atelier/index.html`
held `canonical https://atelier.maxpetrusenko.com/` while nothing deployed it. Anything declaring a
canonical, a `sameAs` or a sitemap entry for a host becomes a live defect the moment someone
re-enables a deploy of that directory — delete it or mark it retired, never leave it "dormant and
harmless".

3. **Sweep the whole repo, not the app.** `git grep -i '<host-or-brand>'` from the repo root. Expect
hits in the dormant legacy static root (root `*.html`), root `robots.txt` / `llms.txt`,
`migration-dashboard.html`, dated checklists and plans, and `.codex/skills/**`. Only a repo-root
inventory tells you that you are finished.

4. **Before deleting a directory, find the workflow steps that read it** — `git grep -l '<dirname>'
-- .github/workflows`. A gate step pointed at a deleted path fails CI on the next push, so it belongs
in the same commit. **Read the COMMITTED file, not the working copy:** `git show
origin/main:.github/workflows/<file>.yml | grep -i '<dirname>'`. The shared tree carries another
lane's uncommitted edits; reporting a leftover that does not exist on `main` sends the next agent to
fix nothing.

5. **Correct the docs that give instructions; annotate the ones that record history.** "The canonical
stays on the subdomain" is an instruction and must be fixed in place, because someone will follow it.
A dated log, plan, checklist or review is a record: add a dated OUTCOME line — what was measured,
what was decided, what must NOT be executed — rather than rewriting it. When a log ranks remediation
options, explicitly close the ones not taken; an unannotated "RECOMMENDED" outlives the situation it
described.

6. **Record the retirement where the next agent looks before acting:** a `retired_hosts` entry under
the owning domain in the domain/routing catalog (so nobody re-adds a DNS record or a CI gate for it),
and the brain page for the property. Never leave the only statement of the new state inside a commit
message.
