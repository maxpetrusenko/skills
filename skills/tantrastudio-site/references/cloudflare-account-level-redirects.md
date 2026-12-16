# Account-level Cloudflare redirects (pages.dev canonicalization)

Why this file exists: the mechanism that keeps `<project>.pages.dev` hosts from
becoming duplicate-indexable copies of the live sites lives **only inside the
Cloudflare account** — it is in no repository, so nothing in git will tell you it
exists, and nothing fails loudly if it is deleted.

## The single mechanism that covers every Pages project

One account-level Bulk Redirect handles all of them:

    account ruleset phase   http_request_redirect
    rule ref                enable_pages_dev_canonicalization
    list name               pages_dev_canonicalization
    action                  redirect, from_list {key: http.request.full_uri}

List entries (301, preserve_query_string + subpath_matching + preserve_path_suffix
+ include_subdomains all true):

    tantra-studio.pages.dev           -> https://tantrastudio.app/
    miamicontactimprov.pages.dev      -> https://miamicontactimprov.com/
    maxpetrusenko-nextjs.pages.dev    -> https://www.maxpetrusenko.com/
    wiki-maxpetrusenko-com.pages.dev  -> https://wiki.maxpetrusenko.com/
    southfloridaqigong.pages.dev      -> https://southfloridaqigong.com/
    geo-analyzer-com.pages.dev        -> https://geo-analyzer.com/

`include_subdomains` is what covers branch previews: `main.<project>.pages.dev`,
`<hash>.<project>.pages.dev` and named branch aliases all redirect.

## Do NOT "fix" this in a project repo

Every in-repo approach is either invalid or redundant, and each was tried:

- `_redirects` with a host-anchored source — **invalid**. A `_redirects` source must
  be a PATH. An absolute-URL line is silently dropped. It reports nothing and never
  fires, which makes it a convincing-looking trap.
- `_headers` — path-scoped and host-blind, cannot see the host.
- A zone Redirect Rule — **can never match `pages.dev`**. `pages.dev` is Cloudflare's
  own zone, so only traffic proxied by a zone you own is ever evaluated.
- `functions/_middleware.js` — this one genuinely works (a Pages Function can read the
  request host), and one existed on tantra-studio. It was retired because the
  account-level rule fires at the **edge, before the request reaches Pages**: the
  middleware's guard branch became unreachable while still costing a function
  invocation on every request to the live custom domain and adding a global failure
  surface to a static site. Do not reintroduce it.

Never express canonicalization as a relative `/*` rule — that matches the custom domain
too and causes a 301 loop on the live site.

## Credentials — the split that trips people up

The credential that can read/write account rulesets and Bulk Redirects is the
**global API key**, not the scoped token. And its two halves live in different
Doppler configs:

    CLOUDFLARE_API_KEY_GLOBAL   api_keys / prd
    CLOUDFLARE_ACCOUNT_ID       api_keys / prd
    CLOUDFLARE_EMAIL            api_keys / dev      <- NOT in prd

Authenticate as `X-Auth-Email` + `X-Auth-Key`. Note:

- `CLOUDFLARE_API_TOKEN` (api_keys/prd) is the Pages-deploy token and **lacks zone
  ruleset edit**.
- `GET /user/tokens/verify` returns `Missing "Authorization" header` for a global key.
  That is expected — the global key is not a bearer token. Verify it instead by
  making a call that needs real permission, e.g. `GET /accounts/{acct}/rules/lists`.

## API shape gotchas (both cost a round trip)

- List `name` may **not contain hyphens** — `invalid_name`. Use underscores.
- `POST /accounts/{acct}/rules/lists/{id}/items` takes a **bare JSON array** of
  `{"redirect": {...}}` objects. Wrapping it in `{"items": [...]}` returns
  `filters.api.invalid_json`.
- `source_url` carries **no scheme** in the item body and must end in `/` when
  `subpath_matching` is on.
- Enabling the list is a separate, third step: a rule in the
  `http_request_redirect` phase entrypoint whose expression is
  `http.request.full_uri in $<list_name>`. Items alone redirect nothing.

## Verify after any change

Both halves matter — redirect the preview hosts, and prove the real domains are
untouched:

    curl -s -o /dev/null -w '%{http_code} -> %{redirect_url}\n' https://<project>.pages.dev/faq
    curl -s -o /dev/null -w '%{http_code} loc=%{redirect_url}\n' https://<custom-domain>/

The second command must be `200` with an EMPTY `loc=`. If a canonical domain returns
a `Location`, the rule is mis-scoped and is redirecting production.
