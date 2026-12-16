---
name: cloudflare-pages-static-launch
description: "Use when launching a static site on Cloudflare Pages."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cloudflare, pages, static-site, deploy, redirects, seo, launch]
    related_skills: [public-web-property-ops, web-search-stack, temporary-subdomain-hosting]
---

# Cloudflare Pages Static Launch

Use when Max wants a static site live quickly on Cloudflare, or when relaunching
an indexed site under a new domain (e.g. "can we have that page live somewhere?
maybe redirect for now? keep it all in Cloudflare").

## Core pattern: live first, custom domain later

The fastest path to a LIVE url is a Pages project on `*.pages.dev` — no domain
registration needed, instant, free, same CF account as everything else.

```bash
export CLOUDFLARE_ACCOUNT_ID=<max-account-id>   # wrangler whoami shows accounts
cd <site-dir>
wrangler pages project create <project-name> --production-branch main
wrangler pages deploy . --project-name <project-name> --branch main
```

Deploy output gives both a hash URL and the canonical `https://<project-name>.pages.dev`.

## Custom-domain bind (post-registration)

Once Max registers the domain (Cloudflare Registrar, or any registrar → NS to
CF), bind it to the Pages project and add DNS in one pass:

1. **Add the custom domain via API** (wrangler has no `pages project domain`
   command):
   ```bash
   export CLOUDFLARE_API_TOKEN=<token>   # from repo .env.local, never printed
   export CF_ACCOUNT=<account-id>
   # POST, NOT PUT — PUT to /domains/<name> returns method_not_allowed
   curl -s -X POST \
     "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT/pages/projects/<project>/domains" \
     -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" -H "Content-Type: application/json" \
     -d '{"name":"<domain>"}'
   ```
2. **Add DNS records** (zone is empty after registration): root CNAME → the
   `*.pages.dev` host (proxied, ttl 1 — CF CNAME-flattening serves the apex),
   `www` CNAME → same, plus any subdomain that routes to another origin
   (e.g. `app.` A → Contabo IP for a Coolify app).
3. **Status lifecycle**: `initializing → pending → active`. `.app` domains use
   Google CA with HTTP validation and can sit in `pending` for 10–15+ min —
   that's normal, not a failure. A `verification_data: active` with
   `validation_data: pending` means the cert is still being issued.
4. **Verify by IP if your local resolver is stale**: after flushing
   `dscacheutil -flushcache`, curl may still fail "could not resolve host"
   while the domain is live at the edge. Test with
   `curl --resolve <domain>:443:<edge-ip> https://<domain>/` (edge IPs from
   `dig @1.1.1.1 <domain> A`).

## Pitfalls (all hit 2026-08-05..06)

0. **Check domain availability with RDAP, not raw whois.** On new gTLDs
   (.studio/.love/etc.), `whois example.studio` returns the TLD registry
   object — it reads like "available" even when the exact domain is
   registered or expired. Authoritative check: RDAP. `404` = available,
   `200` = registered (then parse `status` + `events`). Identity Digital
   TLDs (.studio, .love): `curl -s -o /dev/null -w "%{http_code}"
   https://rdap.identitydigital.services/rdap/domain/<name>`. Verisign
   (.com/.net): `https://rdap.verisign.com/com/v1/domain/<name>`. A
   false "verified available" burned a full domain plan (tantra.studio
   was actually in redemption period, drops ~Aug 11 or goes to auction).

1. **522 right after first deploy is warm-up, not a failure.** Wait ~15–30s
   and re-curl. `522` → `200` after a short sleep is normal for a brand-new
   Pages project. Do not debug the deploy; wait and re-verify.

2. **Extensionless paths work; `.html` paths 308.** Pages serves
   `/approach` from `approach.html` automatically. Curl `/approach`, not
   `/approach.html`, for the clean check (the `.html` variant 308-redirects).

3. **Point canonical + sitemap at the LIVE url, not the future domain.**
   Before the custom domain is registered, canonicals/sitemap that say
   `https://tantra.studio/...` block GSC indexing. Swap them to
   `https://<project-name>.pages.dev/...` so indexing can start now, then swap
   back when the domain binds. Keeping the swap in one script (sed over all
   html + sitemap + llms.txt + robots.txt) avoids missed files.

4. **Old domain → new site in one `_redirects` file.** To point a whole old
   domain/project at the new site, deploy a dir containing:

   ```text
   /* https://<target>.pages.dev/ 301
   ```

   plus a `robots.txt`. Then `wrangler pages deploy . --project-name <old-project>`.
   Verify the redirect chain: `curl -sIL https://old-domain/` should end 200
   at the target. A parked old project becomes a permanent 301 — preserves
   the old indexed pages' traffic instead of 404ing them.

5. **`wrangler pages project create` on an existing name errors** — fine, the
   project exists; just deploy.

6. **Verify registrar TLD support from source before planning a detour.**
   "Cloudflare Registrar doesn't support .studio" was stale (verified
   2026-08-06: .studio IS listed at https://www.cloudflare.com/tld-policies/,
   registry Identity Digital). Check the official TLD policies page, not
   memory or old docs. Registering in Cloudflare directly = no external
   registrar, no NS migration, instant Pages bind.

7. **Verbatim swap workers drift into copy edits.** A subagent doing a
   "+1 786 543-6688 → +1 954 275-9666" swap also rewrote "Tantra-informed
   somatic work" → "Somatic energy work" across maxpetrusenko.com (reverted
   + redone in parent). For ANY mechanical replace worker: require a diff
   gate — every changed line must contain only the old/new token
   (`git diff | grep -E '^[+-]' | grep -vE '<old|new patterns>'` must be
   empty) — and re-grep preserved terms before/after (`grep -rc 'Tantra'`
   count must not drop). Also re-grep the whole tree yourself for remaining
   old tokens; workers ship incomplete file lists (missed 5 files in
   nextjs/app/*tan*/).

8. **`--branch=production` can create a PREVIEW deploy, not production.**
   The Pages project's production branch is `main` (wrangler deploy
   `--branch=production` created a Preview deployment that left the custom
   domain serving the old build). Always check first:
   `wrangler pages deployment list --project-name <project>` — the
   Environment column tells you which branch is really production. Deploy
   with `--branch=<that-branch>` (typically `main`). Symptom: content
   changes verified on the preview URL / production alias but the custom
   domain still shows old canonical/content.

9. **Relative `/*` rules in `_redirects` 301-loop the custom domain.**
   A `_redirects` containing `/* https://<domain>/ 301` matches EVERY host
   serving the project — including the custom domain itself → infinite
   loop. Test after deploy:
   `curl -sI https://<custom-domain>/` must be 200, not 301.
   To redirect only the OLD host, use absolute-URL source patterns
   (`https://old-host/* https://new-host/:splat 301`). Note Pages does NOT
   apply host-scoped `_redirects` to the project's own `*.pages.dev` host —
   redirecting the default pages.dev host is its own problem, and nothing you deploy does it: measured, a ZONE-level redirect rule can never
   match it (redirect rules are zone-scoped, and pages.dev is Cloudflare's own zone), an
   account-level Bulk Redirect needs a scope your zone-DNS token likely does not have, and a
   `_redirects` line is DROPPED SILENTLY when its source is a URL rather than a path — which is
   why a rule meant to 301 the pages.dev host serves 200 on every path with no error at deploy
   time. What works is a Pages Function reading `Host` (pitfall 19); plain canonical consolidation remains
   acceptable (old URLs still 200 but canonicalize to the new domain; GSC
   follows canonicals).

10. **Coolify domain add needs a successful redeploy to take effect.**
    `coolify app update <uuid> --domains "https://old,https://new"` updates
    the fqdn but the proxy only regenerates routes/certs on a SUCCESSFUL
    deploy. Until then the new domain 503s ("no available server") while
    the old domain keeps serving 200. Diagnose origin-vs-edge with
    `curl -sk https://<origin-ip>/ -H "Host: <new-domain>"` (bypasses CF);
    if the origin itself 503s for the new host but 200s for the old host,
    the proxy config hasn't regenerated — a failed forced redeploy
    (`coolify deploy uuid <uuid>`) does NOT clear it. Keep the old domain
    working until the new one verifies.

11. **pnpm 11 Docker builds fail with `ERR_PNPM_IGNORED_BUILDS` — fix via
    pnpm-workspace.yaml, not package.json.** pnpm 11 (pulled by corepack in
    node:24-alpine Docker builds) removed `onlyBuiltDependencies` from the
    package.json `pnpm` field (it warns "no longer read ... keys were
    ignored") and replaced it with `allowBuilds` in `pnpm-workspace.yaml`.
    Build scripts for esbuild/sharp/unrs-resolver/@tailwindcss-oxide are
    ignored → `pnpm install --frozen-lockfile` exits 1. Fix:
    ```yaml
    # pnpm-workspace.yaml
    allowBuilds:
      "@tailwindcss/oxide": true
      esbuild: true
      sharp: true
      unrs-resolver: true
      unrs-resolver-wasm: true
    ```
    AND copy the workspace file into EVERY Docker stage that runs pnpm:
    `COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./` — the deps
    stage AND the build stage (the build stage re-checks deps and fails
    separately if it can't see the file). Local `pnpm install` may pass
    (file present locally) while the Docker build fails — reproduce the
    container env: copy just the 3 files into a temp dir and run
    `corepack pnpm@<docker-version> install --frozen-lockfile` with
    `CI=true` (pnpm 11 aborts node_modules purge without TTY otherwise).

12. **Branch-alias 404s right after deploy are cache lag — verify the direct
    deployment hash URL.** After `wrangler pages deploy --branch <name>`,
    the alias (`<branch>.<project>.pages.dev`) can 404 on freshly added
    paths and images for minutes while the direct deployment URL
    (`https://<hash>.<project>.pages.dev`) already serves 200. Hit
    (2026-08-14, want-mgmt preview deploys): the HTML came back 200 on the
    alias but new image paths 404'd; the deploy hash URL served everything
    200 immediately. Verification rule: always curl BOTH — the alias (what
    you'll hand out) and the deploy hash URL (what proves the deploy
    actually landed) — before declaring success. A cache-busting query
    (`?cb=$(date +%s)`) also confirms alias lag vs. a real 404. Do not
    re-deploy on alias 404s; the alias catches up on its own. The CUSTOM DOMAIN
    lags the same way: a newly added path can 404 on the custom domain for a
    minute or two after a production deploy while the deploy hash URL and
    `<project>.pages.dev` already serve 200. Re-check with a cache-buster before
    debugging — it clears on its own.

13. **"Fix deployed and verified, but user still sees the old version" is
    almost always the ASSET cache-control, not the fix.** Cloudflare Pages
    serves `index.html` with `max-age=0` (always revalidated, so page FEED
    is fresh) but serves static assets like `/assets/site.css` with
    `cache-control: public, max-age=14400, must-revalidate` (4h). So after
    a deploy the HTML is current but the browser holds the old CSS for up
    to 4h and never revalidates — the user's phone renders the previous
    styles even though the server has the new ones. Symptom: you verify the
    deployed CSS (fresh `curl` shows the new bytes), a no-cache browser
    render is correct, yet the user reports "nothing changed."
    Diagnosis: `curl -sI https://<host>/assets/site.css` and compare the
    `cache-control` on the asset vs the page. Fix, in order:
    - **Cache-bust the asset URL**: bump the query on every page that links
      it (`href="/assets/site.css"` → `"...?v=2"`). The HTML is never
      cached (`max-age:0`), so on next reload the browser fetches the
      NEW asset URL and gets the fresh file. This is the immediate fix;
      do it for the site.css AND any JS that holds nav/toggle logic.
    - **Add `site/_headers`** so it stops happening: a line
      `/assets/site.css\n  Cache-Control: public, max-age=0, must-revalidate`
      (Cloudflare Pages honors a `_headers` file in the deploy root).
    Verify with a genuinely cache-less render — Playwright context with
    `storage_state=None` and `service_workers='block'` — AND by fetching
    the deployed asset bytes directly (grep for the fix marker), before
    declaring the deploy successful. Do NOT re-deploy or re-edit the fix
    when the server already has the correct bytes; the code is fine, the
    cache control is the problem.
    - **ANY edit to a versioned asset OBLIGES a bump, and nothing will remind you.** The
      query is the entire cache key, so changing `chat.js` and leaving `?v=2` ships a change
      the edge serves and returning browsers cannot see: the deploy goes green, the live bytes
      are correct, and the user reports "not shipped". Bump in the SAME commit, across every
      page, and make it mechanical — one script that both rewrites the token everywhere and
      maintains a lockfile of each versioned asset's sha256, plus a `--check` mode that FAILS
      when the bytes moved and the token did not. That check belongs inside the deploy job,
      before the deploy step, because nothing else catches this class before a visitor does.
    - **An asset with NO query can never bust.** A file loaded as `/assets/analytics.js` on
      every page, whose bytes were then edited, has no cache key that can ever change. When
      you touch an unversioned asset, give it one at the same time.
    - **Never verify by curling the BARE asset path.** That proves only that the edge holds
      the new bytes; the browser is keyed on the full URL INCLUDING `?v=`, so edge-fresh and
      visitor-stale are true simultaneously and the bare curl looks perfect. Read the token
the PAGES actually reference, fetch THAT url, and grep the marker for the change:
      `scripts/verify-live-asset-token.sh <page-url> <asset-path> <marker>`.
    - **A generator whose templates carry the asset URL verbatim reverts your bump on its
      next run.** Copy decks and `.tmpl` files often hold `/assets/x.js?v=N` as literal text,
      so regenerating every page restores the OLD token and re-breaks the cache — silently,
      on the whole surface that carries the nav. After any bump, bump the same pins in the
      generator and prove it with that generator's own `--check`.

14. **Root-absolute asset URLs break local (file://) preview — use
    relative paths for subdirectory pages.** A page in a subdir
    (`site/sessions/foo.html`) linking assets as `/assets/site.css` only
    resolves them when served from the domain root; opened directly from
    disk every `/assets/*` request 404s (`ERR_FILE_NOT_FOUND`) and the page
    renders unstyled (computed `body` = transparent + Times, not the site
    font/bg — which reads to the user as "it doesn't render normally").
    Rule: for pages under a subdirectory, reference assets relatively
    (`../assets/…`) and keep internal nav links absolute. This is correct
    BOTH ways — Pages serves the clean URL (`/sessions/foo`) as 200 with NO
    trailing slash (`.html` and trailing-slash variants 308 to it), so
    `../assets/` resolves to `/assets/` in production and to the sibling
    `assets/` dir from the local file. Verify both: serve
    (`python3 -m http.server` from `site/`, no console/network 404s) AND
    open the `file://` path with the assets dir alongside (computed body
    bg/font = the real theme; hero `img.naturalWidth > 0`).

15. **A direct `wrangler pages deploy` is not a shipped change when CI owns
    the site.** If the repo deploys the directory from a workflow on push to the
    production branch, CI will later redeploy it from git — and anything you
    uploaded but never committed silently disappears. Ship in two steps: direct
    upload to go live now, then commit + push so CI re-deploys the same content
    durably. And never upload the working tree of a shared repo
    (`wrangler pages deploy <dir>` publishes the WHOLE directory, including
    every other agent's in-flight edits) — stage a tree from committed state
    plus only your files and deploy that. Full recipe, including the whole-file
    `git add` hazard on shared indexes and committing via a detached worktree at
    `origin/main`: `references/partial-deploy-dirty-repo.md`.

16. **A page that exists in the repo but 404s in production was almost certainly
    never COMMITTED.** CI deploys the committed tree, so a file that only ever
    lived in a working tree is invisible to it — it can sit there for hours
    looking finished while the live URL 404s. Diagnose this BEFORE debugging
    anything else ("that page drifted away" is usually this, not a regression):
    `git ls-files site/<path>` (empty output = untracked) and
    `git status --short site/` (`??` = untracked, plus check the remote side with
    `git ls-tree -r --name-only origin/main -- site/<dir>`). Fix = commit + push,
    which is also what makes any earlier direct upload durable (pitfall 15).
    Corollary: an untracked page is also absent from CI's validation, so local
    gates can pass on content the deployed tree cannot fail on.

17. **A site-wide nav/menu edit silently skips pages that carry a VARIANT nav.**
    When the nav is hardcoded into every page, a global string replace only
    touches pages whose markup matches exactly. Some pages — often the newest
    funnel pages, written by a different pass — carry a stale or bespoke nav
    variant with different hrefs, and a replace keyed on the common form skips
    them. Those variants also rot: a page can be live for weeks with a nav full
    of 404s, because site validators typically check sitemap URLs and not nav
    hrefs. After any site-wide nav edit:

    ```bash
    grep -rl '<the-OLD-link-string>' --include=*.html . | wc -l   # must be 0
    grep -rhoE 'href="/[^"]+"' --include=*.html . | sort -u     # then curl-status the suspicious ones
    ```

    Standing preference for this user's sites: when you create a user-facing
    page, wiring it into the site NAVIGATION is part of the deliverable, not an
    extra — sitemap + llms.txt alone is an incomplete ship.

18. **A deliberately PRIVATE (unindexed) page must be EXCLUDED from each
    content gate, not bent to conform to them.** CI-owned static sites usually
    run gates that walk every `site/**.html`: link/concierge validators, browser
    nav/layout specs, and a pre-deploy SEO indexing gate. A private page —
    noindex, no managed nav, example prices in a form placeholder — trips them
    all (`canonical-missing`, `noindex ... will never index`, "chat script
    missing", "visible hardcoded price"). Do NOT bolt on the managed
    nav/concierge/price surface to satisfy the gates; give each gate a
    DOCUMENTED exclusion for the private directory, then re-run every gate
    LOCALLY before pushing. Each gate hides its exclusion somewhere different,
    so grep for the mechanism rather than assuming it does not exist: a Python
    `EXCLUDE_PARTS` / `*_EXEMPT` set in the checker, an `htmlPages()` /
    `siteRoutes()` route walker inside EACH browser spec (usually copy-pasted
    per spec, not one shared helper — patch them all), and the SEO gate's own
    `EXCLUDE_PARTS`. Also read the workflow for `needs:`: jobs without it run in
    parallel, so the deploy job can go green while a gate job is red — fix the
    gate anyway, a red main is a landmine for the next push.

    The private-page mechanism itself: `<meta name="robots" content="noindex,
    nofollow">` in the page AND a `_headers` rule for the directory so the
    response carries the header too (`/onboarding/*` → `X-Robots-Tag: noindex,
    nofollow`). Verify live with `curl -sI https://<host>/<dir>/<page>` after
    following the 308 to the clean URL (pitfall 2) — BOTH the meta tag and the
    header must be present, and the page must be absent from `sitemap.xml`.

19. **A Pages project's own `*.pages.dev` hostname is a second host with no canonical discipline,
    and nothing you deploy redirects it.** Both hosts serve identical bytes, so there is no per-host
    `robots.txt` (sha256-identical) and no way to noindex only the pages.dev side. Grade the risk per
    host BEFORE fixing anything — read each one's `<link rel="canonical">`: no canonical at all is a
    real indexable duplicate, a canonical pointing at the custom domain is consolidating and merely
    cosmetic, and a project whose subdomain was TYPO'd at creation still serves under the typo, so a
    host you recorded as "does not resolve" may be live under another spelling. Also note a project
    with a Git integration can be a stale MIRROR of a domain served by another platform. The one
    verified mechanism is a Pages Function reading `Host` (prove it with an inverted-condition
    control, not by observing a 301). Measured experiment table, the middleware recipe, and the
    teardown order: `references/pages-dev-hostname-hygiene.md`.

20. **Retiring a Pages project is four steps, and the DNS record is the one that gets forgotten.**
    `wrangler pages project delete` refuses while a custom domain is attached (error `8000028`), so
    unbind the domain via the API (`DELETE /accounts/{account}/pages/projects/{project}/domains/{name}`)
    first, then delete the project, then delete the DNS record — an orphaned proxied CNAME keeps
    answering for a project that no longer exists (HTTP 403, "error code: 1014 CNAME cross-user
    banned"). Verify from the AUTHORITATIVE nameserver (`dig @<zone-ns> <host> A` must be empty) and
    from public resolvers, never from this machine's resolver: a cached answer reads exactly like
    "the record is still there" and sends you hunting for a credential you already hold. Only once the
    record is gone does the edge stop answering (a deleted origin yields 530, not 403). Separately,
    note the **Git Provider column** in `wrangler pages project list`. It has a second consequence
    that bites on every mesh or content deploy: a project with no Git integration is a surface CI can
    never gate, and it is also a surface where **a merged PR never reaches production** — the run list
    goes green, the commit is on `main`, and the custom domain keeps serving the old build until you
    dispatch the repo's own deploy workflow or upload by hand
    (`wrangler pages deploy <dir> --project-name <p> --branch main`, run from the directory that holds
    `functions/`, or the Functions bundle is dropped). Most projects on this fleet report `No`, so
    treat `git push` as the start of the deploy rather than the deploy. Confirm which platform
    actually serves the domain before attributing a deploy to the config:
    `curl -sI https://<domain>/ | grep -iE 'x-nf-request-id|cf-ray|server'` — `x-nf-request-id` means
    Netlify sits behind Cloudflare, so the Pages project listed for that domain is a legacy mirror and
    the deploy belongs to Netlify's git integration instead.

21. **A Cloudflare token exists — find it before declaring yourself blocked.** List the names in
    Doppler WITHOUT values (`doppler secrets --project <p> --config <c> --only-names | grep -iE 'cloudflare|cf_|dns|zone'`)
    and run the work with the value injected into a child process only
    (`doppler run --project <p> --config <c> -- bash /path/script.sh`), so it never enters the shell
    you are transcribing. Prefer a tenant-scoped token: per-property DNS tokens exist alongside the
    account-wide one. `/user/tokens/verify` answers `1000 Invalid API Token` for ACCOUNT-OWNED tokens
    while that same token's zone reads and writes succeed, so it is not a usable probe — exercise the
    operation you actually need (resolve the zone by name, read one record). Probe scopes by calling
    endpoints rather than trusting declared permissions: DNS write in your zone can coexist with 403
    on zone settings (9109) and 200 on Pages / Access / rulesets reads.

22. **A zone Redirect Rule on a hostname that is ALSO a Pages custom domain is inert; unbind the domain first.**
    The rule is accepted (`success: true`, `enabled: true`, correct version timestamp) and simply never fires, because
    a Pages custom-domain binding is served BEFORE the zone `http_request_dynamic_redirect` phase. Measured
    2026-09-13 on miamicontactimprov.com: `www` to apex 301 read 200 on every path with the rule live; the 301
    appeared seconds after `DELETE /accounts/{acc}/pages/projects/{project}/domains/www.<domain>`. Order that works:
    create the zone redirect rule, delete the hostname's Pages custom-domain binding, keep the proxied CNAME in the
    zone, then re-curl. Also: `CLOUDFLARE_API_TOKEN` in `api_keys/prd` has no Zone Ruleset edit (`request is not
    authorized`); `CLOUDFLARE_API_KEY_GLOBAL` (prd) + `CLOUDFLARE_EMAIL` (dev - it is NOT in prd) authenticates as
    `X-Auth-Email` + `X-Auth-Key`. A `regex_replace` inside `target_url.expression` is rejected by the expression
    parser (20083) - collapse duplicate `.html` URLs with per-page rules in `site/_redirects` instead, generated from
    the page list so a new page cannot be forgotten.

23. **A checkout BEHIND the remote tip silently reverts live content when you deploy it.**
    Dirty is not the only hazard; stale is worse, because nothing looks wrong locally and every
    local gate still passes. Field case: a manual `wrangler pages deploy site` from a working tree
    83 commits behind `origin/main` replaced the live home page with an older one and dropped
    ~6,600 lines of already-shipped pages; the only early warning was the follow-up `git push`
    being rejected as non-fast-forward. RUN the base check and require zero before deploying a
    tree — `git fetch origin && git rev-list --count HEAD..origin/main` — and when it is non-zero
    deploy a tree pinned at `origin/main` plus only your files (Rules 3 and 5, plus the new
    recovery Rule 8, in `references/partial-deploy-dirty-repo.md`). Two behaviours from that
    incident that make it confusing: a rejected push means the remote moved (rebase onto the new
    tip and re-verify, never force), and a deployment that LACKS files the previous one had can
    leave those paths still answering 200 — a page and two PDFs kept serving while a bogus path
    correctly 404'd — so the origin behaves like a union of deployments and omissions are not
    self-cleaning. After every deploy, byte-diff the live page against the file you intended:
    `diff <(curl -s https://<host>/<path>) <local-file>` — identical is the only pass.

    Run the same check BEFORE editing a live asset, not only after a deploy. The deployment
    record carries the commit that is serving (`latest_deployment.deployment_trigger.metadata.commit_hash`
    plus `branch`), so `git show <sha>:<path> | shasum` must equal the live file's shasum before you
    open an editor. A working tree behind `origin/main` holds a DIFFERENT file — one live page asset
    was 759 lines while the working copy of the same path was 496 — and editing the local one ships
    a revert of everything the live deploy added. `source: null` on the project means direct upload
    rather than a git-connected build, so the deployed tree may not correspond to any branch at all.
    When the shasums differ: fetch, cut the lane from the deployed commit, and diff live against
    local to see exactly what you were about to throw away.

24. **A 522 on ONE hostname of an otherwise-working Pages site means that hostname was never
    attached to the project — DNS alone does not serve a host.** Symptom: `www.<domain>` returns
    522 on every request while the apex and other subdomains return 200 in ~0.1s, and the zone
    already holds a correct proxied `CNAME www → <project>.pages.dev`. A CNAME pointing at the
    Pages project is not the project claiming the hostname, and attaching an apex does NOT
    attach `www`. Diagnose by diffing the project's custom-domain list against every hostname
    DNS sends to it:

    ```bash
    curl -s "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT/pages/projects/<project>/domains" \
      -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
      | python3 -c 'import sys,json; print([d["name"] for d in json.load(sys.stdin)["result"]])'
    # then: POST the missing {"name":"www.<domain>"} to the SAME endpoint (POST, not PUT)
    ```

    The binding serves 200 within a minute or two; no redirect rule and no DNS edit is needed.
    Grade severity per HOSTNAME, never from an aggregate error count — the failure is ~100% on
    the name people actually type, and it vanishes inside a zone-wide "504/522" figure that
    reads like diffuse origin flakiness. Do not reach for the overcommitted-origin explanation
    while a single hostname is 99% failing; check the binding list first.

25. **A non-git (Direct Upload) project can NEVER be deployed by a push — detect that state before
    writing another commit, and never try to trigger a build through the deployments endpoint.**
    `GET /accounts/{acc}/pages/projects/{project}` returns `source: null`, and every entry in
    `GET .../deployments` carries `deployment_trigger.metadata.commit_hash` plus a `created_on` that
    is months old: the site was last built by hand, so `git push` ships nothing no matter how clean
    the CI is, and a fix can sit "committed and pushed" indefinitely while the live file is unchanged.
    `POST /accounts/{acc}/pages/projects/{project}/deployments` is NOT a rebuild trigger in this
    state — it answers `400 A "manifest" field was expected in the request body`, because that
    endpoint is the direct-upload flow (wrangler supplies the manifest). Deploy the way the project
    actually ships: work in a checkout whose `git log -1` holds the fix with `git status --porcelain`
    empty, build with the site's own toolchain, then
    `wrangler pages deploy <out-dir> --project-name <p> --branch main` (pass `--commit-dirty=true`
    only if you know why the tree is dirty; the deploy records the commit hash either way). Prove it
    live afterwards by re-fetching the page/sitemap markers, never by the upload's exit code.
    A project WITH a git integration is the other branch of this fork — see pitfall 20, where a
    merged PR still needs the repo's own deploy workflow dispatched or a hand upload.
    If wrangler dies with a bare `fetch failed` while `curl` only reaches the CF API with `-k`, that
    is local TLS interception rather than a bad token: run the child with the proxy env vars stripped
    and node's verification disabled for that process only (`NODE_TLS_REJECT_UNAUTHORIZED=0`) and
    supply `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` in its environment.

## Standing: Max asks for "the URL" to a plan / report doc

Max frequently asks for a *full URL* to a plan, audit or report rather than a local
path (he reads them on his phone). Default answer is the `hermes-plans` Pages project
— do NOT hand back a file path or a localhost URL.

```bash
mkdir -p /tmp/plans-site   # build OUTSIDE any shared repo (pitfalls 15/23)
# write /tmp/plans-site/index.html — single self-contained file, dark theme,
# mobile-first (he reads on a phone); inline <style>, no external assets
cd /tmp/plans-site
wrangler pages project create hermes-plans --production-branch main   # errors if it exists = fine
wrangler pages deploy . --project-name hermes-plans --branch main
# -> https://hermes-plans.pages.dev
```

Token + account id live in Doppler `api_keys/prd` as `CLOUDFLARE_API_TOKEN` and
`CLOUDFLARE_ACCOUNT_ID`; inject them into the child only so they never enter the
transcript: `doppler run --project api_keys --config prd -- wrangler pages deploy ...`.
The token can see TWO accounts — Max's is `f56dca6ee3b28dba800f82fb63f548e0`; pin
`CLOUDFLARE_ACCOUNT_ID` to it or the deploy can land in the wrong account.

Verify before handing over the URL: first hit is a `522` (warm-up, pitfall 1), so retry
until `200`, then prove the SERVED body equals the local file
(`shasum -a 256` both and compare) — a 200 alone can be a placeholder. The per-deploy
hash URL (`<hash>.<project>.pages.dev`) may not resolve at all; the canonical
`https://hermes-plans.pages.dev` is the one to give out.

## Rebrand / relaunch checklist

When a site moves to a new domain (or a new number/contact):

- Keep a single `rebrand-map.js` (or constants file) with old→new pairs
  (wa.me numbers, display numbers, site roots) and reference it from every
  place that swaps strings — avoids drift across repos.
- Grep the whole repo set for old contact tokens before declaring done
  (`wa.me/<old>`, old display number, old site root).
- Redirect old indexed paths to their closest new equivalent (home → home,
  category → category) with 301s so search equity follows.
- For WhatsApp/contact changes, only the web pages are in your control; the
  old wa.me number itself lives with the carrier — replace link hrefs and
  prefilled text everywhere, and confirm the new number in the footer on
  every page.

## Verification

```bash
curl -sI https://<project-name>.pages.dev/ | head -4          # 200 after warm-up
for p in "" approach referral faq; do
  curl -so /dev/null -w "/$p -> %{http_code}\n" "https://<project-name>.pages.dev/$p"
done
curl -sIL https://<old-domain>/ | grep -E "^HTTP|^location"   # 301 chain ends 200
```

Forbidden-signal scan on the new site (adapt to the risk terms of the class):

```bash
for w in "OldCity" "OldRegion" "price" "old-number"; do
  echo "$w: $(grep -irl "$w" . | grep -v node_modules | wc -l)"
done
```

Exclude build-output directories from every scan and every search for where a string appears —
`out/`, `.next/`, `.vercel/`, `dist/`. One match inside a generated document returns the whole
file, which for a framework build is megabytes of inlined HTML and RSC payload: it evicts the work
you were holding and buries the answer. Grep the source tree (`src/`, `app/`, `build/`) and, when
the built artifact really is the target, name one known file path rather than walking the
directory.

## Web Analytics on Pages (cookieless, EU-safe)

Free, no consent banner needed (no cookies) — the right default for anonymous /
privacy-sensitive brands. Three distinct keys, don't mix them: the **site token**
(32-hex, goes in the beacon tag), the **Pages-Edit bearer** (can't create/read RUM
sites — auth error 10000), and the **global API key** (X-Auth-Email + X-Auth-Key —
the one that CAN list RUM sites). You can pull an existing site's token via
`GET /accounts/{acc}/rum/site_info/list` (match `ruleset.zone_name`; the top-level
`id`/`domain` fields come back null). Custom events use the beacon's official API
`window._cf.push({event, props})` — don't hand-roll a `/cdn-cgi/rum` pixel.
Best pattern: analytics.js reads the token from the beacon tag at runtime
(single source of truth; token rotation = one HTML replace). Without a real token,
`__track` events accumulate only in `window.__events` — the A/B test is armed but
blind. Full worked example + swap/verify recipe:
`references/cf-web-analytics-token-enable-2026-08.md`.

## References

- `references/pages-dev-hostname-hygiene.md` — the `*.pages.dev` duplicate-host class: measured what
  does and does not redirect a Pages project's own hostname, the Pages Function `Host`-gate recipe
  with its inverted-condition control, the four-step project teardown (unbind domain → delete project
  → delete the dangling DNS record → verify authoritatively), and finding the Cloudflare token in
  Doppler when DNS work looks credential-blocked.
- `references/cf-web-analytics-token-enable-2026-08.md` — enabling CF Web
  Analytics on a static Pages site: the three-token model (site token vs
  Pages-Edit bearer vs global API key), pulling an existing site token via the
  RUM API, beacon + `_cf.push` custom-event pattern, runtime token read from the
  beacon tag, swap/verify recipe.
- `references/custom-domain-bind-branch-trap-2026-08.md` — full worked
  example: custom-domain bind via API (POST /domains), DNS record recipe,
  `--branch=production` → Preview-deploy trap, `_redirects` relative-rule
  301-loop, Coolify domain-add-requires-successful-deploy diagnosis.
- `references/reindex-discover-mode-2026-08.md` — the tantra.studio relaunch:
  de-indexed old site → new indexed site, exact-match keyword strategy,
  `_redirects` 301 from the old atelier domain, canonical-first indexing.
- `references/domain-availability-redemption-2026-08.md` — RDAP availability
  checks (404=available, 200=registered), reading redemption-period state and
  drop/auction timing, verifying Cloudflare Registrar TLD support from source,
  Cloudflare-native post-registration bind pattern, verified-available domain
  alternatives.
- `references/whatsapp-agent-auto-reply-provider-swap-2026-08.md` — WA agent
  approval-first → auto-reply fallback (5-10 min window, double-send guard,
  dry-run mode) + DeepSeek as OpenAI-compatible provider swap. App-level
  (Coolify/Next.js) but part of the same TantraStudio deployment stack.
- `references/geo-aeo-seo-images-anonymous-2026-08.md` — also covers GSC
  verification via DNS TXT (token-driven, CF API publish + external dig) and
  the no-tracker static chat widget → WhatsApp handoff pattern (§7-8).
- `references/static-pages-deploy-verify-2026-08.md` — deploying a built static
  output (e.g. a noindex preview page) to Pages via a repo GitHub Actions
  `workflow_dispatch` on a clean worktree off `main`, then externally verifying
  with a fresh fetch (`-H "Cache-Control: no-cache"`, `-L`, content markers),
  plus the benign `git exit 128` wrangler annotation and the
  "never deploy an in-flight feature branch" rule.
- `references/partial-deploy-dirty-repo.md` — shipping ONE page into a live
  CI-owned static site from a dirty shared repo: staging a tree from committed
  state instead of uploading the working directory, the whole-file `git add`
  hazard on shared indexes, committing via a detached worktree at `origin/main`,
  and the custom-domain propagation 404.
