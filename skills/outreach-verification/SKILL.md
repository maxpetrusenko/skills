---
name: outreach-verification
description: Use when verifying unsolicited offers before replying.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [security, outreach, phishing, email, dm, verification, social-engineering]
    category: security
    related_skills: [google-workspace, freelance-job-applications, career-application-negotiation]
---

# Outreach Verification (email & DMs)

## When to use

Max forwards an unsolicited message — email or DM — that offers something (podcast
slot, free credits, sponsorship, prize) or asks him to reply/claim/verify. The task is
usually phrased as "review this", "is this legit", "apply/claim if safe", or
"send me the reply". Job: decide legitimacy with evidence, never complete unsafe asks,
and produce a copy-ready reply only when warranted.

## The verification ladder (do ALL of these before any reply)

1. **Email: check auth headers via the Gmail API** (gws CLI, not a paste-read):
   ```bash
   gws gmail users messages list --params '{"userId":"me","q":"QUERY","maxResults":10}' --format json
   gws gmail users messages get --params '{"userId":"me","id":"ID","format":"full"}' --format json
   ```
   Parse with Python (strip the `Using keyring backend: keyring` banner via
   `raw[raw.find('{'):]`). Inspect in order: `delivered-to`, `return-path`,
   `message-id` + `received` (mail provider), `authentication-results`,
   `dkim-signature`, `arc-authentication-results`, `reply-to` mismatch.
   A legit send shows DKIM=pass, DMARC=pass, SPF=pass with the signing domain matching
   the visible sender domain.

2. **Domain checks (terminal, read-only):**
   - `dig +short MX domain` — provider must match the `received` chain (e.g. Zoho).
   - `dig +short TXT domain | grep spf` — SPF record present and plausible.
   - `curl -sI https://domain` — site serves 200 (HTTP 200 + `server: cloudflare` etc.).

3. **Name/claim cross-check against public records:** web_search the platform + sender
   name + the product. A name mismatch (email signs "Kenzi Moriyama", public records
   show host "Kenzi Wang") is a yellow flag, not disqualifying when auth passes and the
   body is genuinely personalized to Max's real work.

4. **DM/short-link triage:**
   - Resolve every `t.co`/short link read-only BEFORE clicking:
     `curl -sL -o /dev/null -w '%{url_effective}\n' --max-time 20 URL`
   - Real domains (e.g. platform.minimax.io) are NOT proof of legitimacy.

5. **Check the ASK, not just the links.** The tell is the requested action:
   - "Reply publicly with your GID / account ID / team ID to claim credits" =
     credential-harvesting pattern even from genuine domains. Never post account
     identifiers in replies or DMs.
   - "Saw you got X running / posted Y" — verify the hook against session history
     (session_search). A fabricated opener + identifier ask = likely social engineering.

6. **Privacy:** if screenshots contain security-question answers (first car, maiden
   name, etc.), they are account-recovery credentials — never store them in the
   wiki/brain, and tell Max so he can rotate if the screenshot was shared broadly.

## Response discipline

- **Safe completion rule:** file the lead with a risk verdict (legit / suspicious /
  unsafe-to-complete), resolve links, and require Max's explicit go before any
  identifier is shared or any external reply is sent.
- For legit invites: draft a grounded reply (accept + specific value points + a
  low-friction next step), deliver the draft to Max for approval, then send only on
  his go. For suspicious asks: say plainly why it wasn't completed and what
  verification would change the verdict.
- Never send the reply externally without Max reviewing the exact composer text.

## Session detail

- `references/outreach-cases-2026-08-06.md` — the two field-tested cases: Web3Unlocked
  podcast invite (legit, full verification trace) and MiniMax H3 free-credits DM
  (suspicious, fabricated hook + GID ask), including the Telegram delivery fallback
  used to hand the reply draft to Max.
