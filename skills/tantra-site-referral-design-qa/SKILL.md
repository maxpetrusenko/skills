---
name: tantra-site-referral-design-qa
description: Use when reviewing Tantra Studio's public referral site.
license: MIT
metadata:
  hermes:
    tags: [tantra, referral, website, copy, design-qa, privacy]
    category: client-projects
    related_skills: [tantrastudio-project, design-review, audit-website]
---

# Tantra Studio Referral Site QA

Use this skill to review and safely improve the Tantra Studio public site. The site is an anonymous, referral-first service brand. The public promise is to help a person find a suitable independent practitioner and make a direct introduction. It is not a booking marketplace, payment intermediary, or directory of invented practitioners.

## When to Use

Use for:

- copy or UX reviews of `/Users/maxpetrusenko/Desktop/Projects/tantraStudio/site`
- checking referral, booking, practitioner, reviews, privacy, or trust language
- visual QA against the restrained warm gray, black, and amber design direction
- validating a local site change before handoff
- checking that public claims remain anonymous, consent-based, and evidence-backed

Do not use this skill to deploy, publish, send messages, invent practitioner data, or modify internal collaborator onboarding without an explicit request.

## Prerequisites

Read these first:

1. `/Users/maxpetrusenko/Desktop/AGENTS.md`
2. `/Users/maxpetrusenko/Desktop/Projects/tantraStudio/AGENTS.md`, if present
3. `/Users/maxpetrusenko/Desktop/Projects/tantraStudio/docs/plans/2026-09-07-tantra-public-referral-fix-phase-0.md`, if present
4. The local `tantrastudio-project` skill

Preserve unrelated worktree changes. Start with:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/tantraStudio
git status --short
```

If available, refresh project context with:

```bash
gbrain search "tantra studio referral"
gbrain query "tantra public site referral messaging"
gbrain get "brain/shared/projects/tantra-studio"
```

## Messaging Contract

Use this as the source of truth for public visitor copy:

> Message us with your location and what you are looking for. We will help you find a suitable independent practitioner, then introduce you directly. The practitioner discusses availability, boundaries, pricing, and next steps with you.

Preferred phrases:

- direct introduction
- help you find a suitable practitioner
- the practitioner discusses details directly
- ask about this practice
- availability and next steps

Avoid client-facing process claims such as:

- we take bookings
- no middleman
- book a session on WhatsApp
- the studio will confirm availability
- the studio will not confirm a booking
- booking forms
- book now, reserve a slot, or checkout language

Educational content may mention booking generically when discussing how someone chooses a practitioner. Direct studio process copy and calls to action must use referral language. Internal collaborator pages may describe practitioner-side booking or referral-fee terms; keep that lane separate from public visitor copy.

The public brand must remain anonymous. Never expose Max or private operating details. Never invent practitioners, reviews, testimonials, credentials, training, availability, pricing, outcomes, or client stories. Do not leave fake Review or AggregateRating JSON-LD, placeholder testimonials, or example review text in source. A visible statement that no verified reviews are published yet is acceptable.

## Design Contract

The current visual direction is warm gray, black, and amber with real hierarchy and restrained depth. Keep the existing system coherent:

- warm gray page background, black navigation and type, amber action accent
- moderate cards, soft corner radii, restrained shadows
- clear editorial hierarchy and readable body copy
- real product or process evidence where a demo is actually relevant
- accessible focus states, mobile-safe layout, and touch targets of at least 44px

Flag these as design debt when present, but do not blindly rewrite them without a screenshot baseline and a clear replacement:

- harsh gradients, rainbow or neon palettes, and pure white default surfaces
- generic Inter-first typography, emoji decoration, sparkle clutter, or liquid-glass chrome
- decorative colored left stripes, bento grids, terminal windows, or generic three-column icon cards
- fake testimonials, arbitrary three-tier pricing, checkmark-bullet filler, or stock “It is not X, it is Y” framing
- excessive drop shadows, hover animation without purpose, animated arrows, and radial-orb decoration

Known deferred polish in the current site: Inter remains in the font stack and em dashes remain in many HTML pages. Treat both as follow-up design work, not as a reason to make a broad mechanical rewrite during a messaging fix. A fixed chat toggle can overlap the first visible lower-section heading on a 390px viewport; record it as a low-priority visual issue unless the task explicitly includes mobile polish.

## Procedure

### 1. Inspect before editing

Check the current diff and locate the relevant pages:

```bash
git status --short
rg -n -i "booking|book a session|middleman|bookable practice|arranged via WhatsApp|confirm availability|studio matches|we match you|practitioner|review|testimonial|ratingValue|reviewCount" site --glob '*.html' --glob 'llms.txt'
rg -n "chat\\.(js|css)\\?v=" site --glob '*.html'
```

Read the page and its linked stylesheet or script before changing it. Prefer a narrow patch. Do not overwrite unrelated dirty files, reformat the whole site, commit, push, or deploy unless explicitly requested.

### 2. Apply the smallest coherent fix

For client-facing CTAs, use referral wording. A safe pattern is:

```text
Ask about this practice on WhatsApp
```

For intake copy, explain that the visitor shares location and intention, Tantra Studio helps identify a suitable independent practitioner, and the practitioner handles details directly after the introduction. Do not promise availability or a booking outcome.

For reviews, remove sample data and make the policy honest. Keep JSON-LD limited to facts supported by the page. Do not add ratings merely to make search results look complete.

### 3. Run static gates

From the repository root:

```bash
python3 site-tools/validate-site.py
python3 site-tools/check-card-pricing.py
python3 site-tools/check-jsonld.py
python3 site-tools/check-analytics-wiring.py
git diff --check
```

Run the contract scans too:

```bash
if rg -n -i 'we take bookings|no middleman|book a session on WhatsApp|the studio will confirm|the studio will not confirm|booking forms|bookable practice|arranged via WhatsApp|confirm availability before|studio matches|we match you' site --glob '*.html' --glob 'llms.txt'; then exit 1; else echo MESSAGE-CONTRACT OK; fi
if rg -n -i 'ratingValue|reviewCount|Replace with the actual review text|Paste the real review text|First name \\+ last initial' site --glob '*.html'; then exit 1; else echo REVIEW-PLACEHOLDER OK; fi
if rg -n 'chat\\.js\\?v=2|chat\\.css\\?v=2' site --glob '*.html'; then exit 1; else echo CHAT-ASSET CACHE OK; fi
```

A generic educational sentence about booking is not automatically a failure. Inspect context and distinguish a general article from a studio CTA or process promise.

### 4. Verify the browser experience

Run a local static server from `site`:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/tantraStudio/site
python3 -m http.server 4173
```

Check `/`, `/referral`, `/sessions`, `/trust`, `/reviews`, `/privacy`, and `/terms` in a browser. Test a fresh visitor state for the chat panel. Expected welcome copy:

```text
Hi, welcome to Tantra Studio. I can answer questions and help you find a practitioner who fits. Tell me what you are looking for today.
```

Expected subtitle: `Questions, referrals, and gentle guidance`.

Expected placeholder: `Tell us what you are looking for…`.

At a 390px viewport, verify:

```js
JSON.stringify({
  viewport: [innerWidth, innerHeight],
  scroll: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
})
```

The two scroll widths must match. Check that the chat toggle is visible, has a touch target of at least 44px, and does not hide essential content. A local static preview may fail to reach the production chat API; classify that as an environment limitation and do not claim live transport proof.

### 5. Report clearly

Return four short sections:

1. Fixed: exact copy, UX, or code changes.
2. Verified: commands, routes, viewport measurements, and screenshots or browser evidence.
3. Deferred: intentional polish such as typography, em-dash cleanup, or chat-toggle placement.
4. Not verified: deployment, production API transport, outbound messaging, or practitioner acceptance unless actually tested.

## Pitfalls

- Do not resolve a wording conflict by publishing both contradictory claims.
- Do not describe the service as a marketplace, booking agent, or payment processor.
- Do not treat a green static validator as proof of production deployment or live WhatsApp transport.
- Do not add fake reviews, star ratings, practitioner profiles, or availability to fill empty states.
- Do not run a repo-wide typography or punctuation rewrite during a focused copy fix.
- Do not use a broad reset, checkout, clean, delete, force push, or deployment command.
- Do not stage or commit unrelated user changes.

## Verification Checklist

Before handoff, confirm:

- public copy describes help finding and directly introducing a suitable independent practitioner
- no prohibited booking or middleman phrases remain in public HTML or `site/llms.txt`
- review pages contain no fabricated examples or rating schema
- chat asset versions are current and consistent
- all four site validators pass
- `git diff --check` passes
- desktop and 390px browser checks show no horizontal overflow
- any API, deployment, messaging, or acceptance proof is labeled accurately
- the final response names remaining polish instead of claiming the site is perfect
