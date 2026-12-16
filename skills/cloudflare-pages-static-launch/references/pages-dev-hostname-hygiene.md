# The `*.pages.dev` duplicate-hostname class

Every Cloudflare Pages project serves its content on `<project>.pages.dev` IN ADDITION to any custom
domain, from byte-identical files. So every Pages project starts life as a duplicate host with no
canonical discipline, and nothing you deploy fixes that by accident.

---

## 1. Grade the risk per host before fixing anything

Fetch each `<project>.pages.dev/` and read its `<link rel="canonical">`:

| What you find | Grade | Why |
|---|---|---|
| canonical points at the custom domain | LOW | consolidates; GSC follows the canonical. Cosmetic. |
| NO canonical at all | **HIGH** | genuinely indexable duplicate — the only real emergency in the class |
| already `noindex` | NONE | nothing to do |
| no custom domain at all | MED (orphan) | nothing canonicalises it, but nothing important is duplicated either |

Two traps in the measurement itself:

- A project created with a **typo'd subdomain** serves under the typo. A host you recorded as "does
  not resolve" can be live under another spelling entirely — enumerate projects, don't trust a list
  of hostnames you typed by hand.
- A project WITH a Git integration can be a stale **mirror** of a domain served by a different
  platform (e.g. the real site on Netlify, the Pages project holding an old build). Check where the
  custom domain actually resolves before treating the pages.dev host as production.

Do not treat the whole class as equivalent. Measure, then fix the two that matter and say plainly
that the rest are cosmetic.

---

## 2. What does NOT work (all measured against a live project)

| Approach | Result | Mechanism |
|---|---|---|
| Zone Redirect Rule / Single Redirect in your own zone | **cannot match the host, ever** | redirect rules are zone-scoped rulesets; `pages.dev` is Cloudflare's OWN zone, so no rule you create for your zone sees that hostname |
| Account-level Bulk Redirects | CF's documented product for hostname-level redirects, but needs an account-level scope | the token that edits your zone's DNS usually cannot create account redirects — probe before promising it |
| `_redirects` whose SOURCE is an absolute URL | **silently dropped** | a `_redirects` source must be a PATH. The line is ignored, the deploy reports success, and the host serves 200 on every path. This is why a rule written to 301 `project.pages.dev` → the custom domain does nothing. |
| `_redirects` with a path-only `/*` | fires on EVERY host | host-blind — it would redirect the custom domain too, so it is unusable as written |
| a per-host `robots.txt` | **impossible** | Pages serves the same bytes on both hosts (sha256-identical), so you cannot noindex just the pages.dev side from the deploy |

---

## 3. What works: a Pages Function reading `Host`

The only mechanism verified to 301 the pages.dev host while leaving the custom domain untouched,
using the Pages-write scope you already have — no DNS change, no Access policy, no account-level
product.

`functions/_middleware.js`:

```js
export async function onRequest(context) {
  const url = new URL(context.request.url);
  // Redirect every *.pages.dev host EXCEPT the project's own production host
  // (drop the second clause to catch the project host too).
  if (url.hostname.endsWith('.pages.dev') && url.hostname !== '<project>.pages.dev') {
    return Response.redirect('https://<custom-domain>' + url.pathname + url.search, 301);
  }
  return context.next();
}
```

Rules for deploying and proving it:

1. Roll it out on a LOW-RISK project first (a stale preview, not a live site), then delete the probe
   project's file and confirm the pre-state deployment is restored byte-for-byte.
2. **Prove the hostname predicate, not the outcome.** An inverted-condition control is the evidence:
   flip the condition so it matches nothing, and the same request must come back 200 with a probe
   marker in the body. A 301 alone does not show which condition fired.
3. Confirm the custom domain is untouched: `curl -sI https://<custom-domain>/` must still be 200.
4. Keep the path and query when redirecting (`url.pathname + url.search`) or you silently drop deep
   links into the homepage.

---

## 4. Tearing down a project (order matters)

1. Unbind every custom domain first — `wrangler pages project delete <project> --yes` refuses while
   one is attached (error `8000028`):
   `DELETE /accounts/{account_id}/pages/projects/{project}/domains/{domain}` (a `POST` adds one).
2. Delete the project.
3. **The DNS record survives the unbind.** An orphaned proxied CNAME keeps answering for a project
   that no longer exists — HTTP 403, `error code: 1014 (CNAME cross-user banned)` — which looks like
   the teardown failed when it did not.
4. Delete the DNS record, then verify from the AUTHORITATIVE nameserver and public resolvers:

   ```bash
   dig +short @<zone-ns> <host> A                    # must be empty
   for r in 8.8.8.8 1.1.1.1 9.9.9.9; do dig +short @$r <host> A; done
   dig +noall +comments @<zone-ns> <host> A | grep -i status   # NXDOMAIN
   ```

   The machine's own resolver keeps serving the cached answer and reads exactly like "the record is
   still there" — the false conclusion that sends you looking for a credential you already have.
   Only once the record is gone does the edge stop answering: a deleted origin yields **530**, where
   the orphan CNAME yielded 403/1014.
5. Check whether anything still LINKS the host (site nav, footer, JSON-LD `sameAs`/`worksFor`). A
   dead hostname left in markup and anchors is a broken reference, not a dormant asset — and do not
   fix it by allowlisting the host in a gate; remove the reference.

---

## 5. The credential is usually already there

When DNS/API work looks blocked, look for the token before reporting a blocker.

```bash
# 1. Find the NAMES — never the values.
doppler projects
for cfg in dev prd; do
  doppler secrets --project api_keys --config "$cfg" --only-names \
    | grep -iE 'cloudflare|cf_|dns|zone'
done

# 2. Run the work with the value injected into the child process ONLY.
doppler run --project api_keys --config dev -- bash /tmp/my-dns-script.sh
```

- Never `export` or echo the value into the shell whose output you are transcribing; have the script
  read it from its own environment and print only results.
- Prefer a **tenant-scoped** token when one exists — per-property DNS tokens sit alongside the
  account-wide one, and the narrow one is the right default.
- `/user/tokens/verify` answers `1000 Invalid API Token` for **account-owned** tokens while that same
  token's zone reads AND writes succeed. It validates user-owned tokens only, so it is not a usable
  probe — a script that stops at step 1 will wrongly report a bad token. Exercise the real operation
  instead (resolve the zone by name, list one record).
- Probe scopes by CALLING endpoints, not by trusting a permissions list: a token that edits DNS in
  your zone can still be refused for zone settings (403 / code 9109) while returning 200 on Pages,
  Access and account-rulesets reads. Say which scope is missing and which command needs it rather
  than working around it.
