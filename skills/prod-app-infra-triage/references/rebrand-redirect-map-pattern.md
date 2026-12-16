# Rebrand redirect map pattern (contact move + site move)

Use this when the practice moves — new WhatsApp number, new primary domain —
and the old surface was indexed. Single rebrand map module instead of
scattered constants across files.

## Pattern

```js
// rebrand-map.js — single source of truth for the old→new mapping
module.exports = {
  oldWhatsappNumber: "17865436688",
  newWhatsappNumber: "19542759666",
  oldDisplay: "7865436688",
  newDisplay: "9542759666",
  oldWaMe: "https://wa.me/17865436688",
  newWaMe: "https://wa.me/19542759666",
  oldSiteRoot: "https://atelier.maxpetrusenko.com",
  newSiteRoot: "https://tantra.studio",
};
```

Use this module as the lookup when generating every `wa.me/<NEW>?text=...`
link across the new site, and as the audit reference for which old-number
references still need updating in the legacy repos.

## Update order when the practice moves

1. **Cheapest redirects first**:
   - Cloudflare Page Rules on the root domain (instant, free, 301). Layered
     redirect map: old `/spirituality*` → new `/approach`, old `/somatic*` →
     new `/modalities`, old `atelier.*` → new `/`, etc. 301 status code, not
     302 — preserves search equity.
   - For Next.js apps: add a `redirects()` block in `next.config.ts` for the
     same patterns.
   - For static Pages projects: add a `_redirects` file with the same map.

2. **Old WhatsApp number** — WhatsApp does NOT redirect contacts; only your
   web pages control the link target. The new site must hard-code the new
   number in every CTA. If a high-volume inbound source still uses the old
   number (old ads, old directory listings, saved contacts on clients'
   phones), keep the old number reachable for at least one billing cycle —
   run both during a transition window.

3. **Old URLs that ranked** — preserve search equity by 301-redirecting to
   semantically equivalent new pages, not all to one root:
   `atelier.*` → `/`, `spirituality*` → `/approach`, `somatic*` →
   `/modalities`, `tantra-massage-ubud` → `/approach`, `mindfold/*` →
   `/research`. A blanket `/old → /` redirect discards category-level
   ranking equity; granular redirects keep it.

4. **Static mirrors** — projects often have Next apps plus root HTML siblings
   (e.g. `maxpetrusenko.com/static/*.html`). Both need the redirects.

5. **AI concierge / messaging** — if the old site had an AI intake or
   WhatsApp Business profile, redirect the templates AND the underlying
   prompt so the new number is the only forward path.

6. **Off-site copies** — LinkedIn, X/Instagram bios, WhatsApp Business
   catalog, Linktree/about, Google Business Profile, practitioner
   directories, cached snippets. Update all of them. The new site is only
   half the work.

## Verification

After deploy, run:

```bash
# 1. The old domain redirects to the new one
curl -sI "https://old.example.com/some-path" | grep -iE "HTTP|location"

# 2. The new number is the only link target on the new site
rg "wa.me/<NEW>" new-site/ | wc -l
rg "wa.me/<OLD>" new-site/ | wc -l   # expect 0

# 3. Old surfaces no longer hard-code the old number
rg "wa.me/<OLD>" old-surfaces/ | wc -l  # expect 0 (after redirects don't matter,
                                       # links do)
```

Expect search snippets and third-party directories to lag. Search Console
URL inspection + recrawl is the only reliable way to surface the new title;
cached snippets can persist for weeks.

## Reference: tantra.studio rebrand (2026-08-05)

Old:
- WhatsApp: `wa.me/17865436688` (+1 786 543-6688)
- Site: `atelier.maxpetrusenko.com`, `maxpetrusenko.com/spirituality*`,
  `maxpetrusenko.com/somatic*`, `maxpetrusenko.com/tantra-massage-ubud`,
  `maxpetrusenko.com/mindfold/*`, plus the same paths inside the Next.js app.

New:
- WhatsApp: `wa.me/19542759666` (+1 954 275 9666)
- Site: `tantra.studio` — content hub home + approach + modalities +
  research + referral + faq + about + inquiry + privacy + 404.

Files needing the old-number update (~28 references across 2 repos) are
listed in `~/Desktop/Projects/tantraStudio/site/DEPLOY-AND-REDIRECTS.md`.

## Pitfalls

- Don't rely on WhatsApp to redirect contacts. It won't. Web pages are the
  only reliable lever.
- Don't use a blanket `/old → /` redirect. Granular redirects preserve
  category-level search equity.
- Don't stop at the live site. Off-site copies (LinkedIn, X, Linktree, GBP,
  practitioner directories, cached snippets) keep the old claim alive.
- Don't forget static mirrors. A Next.js app plus a parallel `static/`
  folder means two redirect surfaces to update.
- Don't claim SEO is fixed immediately. Snippets can lag until recrawl,
  even with 301 in place.