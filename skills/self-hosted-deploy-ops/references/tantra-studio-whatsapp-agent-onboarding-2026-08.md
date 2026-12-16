# Tantra Studio WhatsApp Agent + Onboarding State (2026-08-06)

Session detail for the TantraStudio app (app.tantrastudio.app, Coolify on Contabo
vmi3203669 / 173.249.52.27, app uuid dj6dgxzvwuyn7e43shdtbu4m).

## The two WhatsApp transports (critical)

- **954-275-9666** = Hermes WhatsApp gateway session on the Mac mini (`maxiclaw`),
  NOT a Meta Cloud API number. `~/.hermes/whatsapp/session/creds.json` exists but
  gateway was disabled 2026-05-26 (`WHATSAPP_ENABLED=false`), allowlist still had
  the retired 786 number. Re-enabling requires re-pairing from the WA app on 9666.
- **TantraStudio app on the VPS** uses Meta WhatsApp Cloud API via
  `src/whatsapp.js` (sendWhatsAppText → graph.facebook.com). It had NO credentials:
  Doppler api_keys prd has only GRAPH_VERSION + SEND_MODE; WHATSAPP_ACCESS_TOKEN /
  WHATSAPP_PHONE_NUMBER_ID / META_APP_SECRET were never provisioned.

## Agent model + auto-reply (deployed, commit 9eb7786 + ca7478e)

- Agent = `src/agent.js`: approval-first drafts + auto-reply fallback.
- Auto-reply: pending draft auto-sends 5-10 min after inbound if owner doesn't
  approve. Env: `AUTO_REPLY_AFTER_MS` (300000), `AUTO_REPLY_HARD_CAP_MS` (600000).
  Implemented in server.js (prod path) AND app/api/* (dev path). store.js has
  scheduleDraftAutoReply / checkAndAutoSendPendingDrafts / markDraftAutoSent;
  guards against double-send; respects whatsAppSendMode (dry-run logs only).
- Provider: DeepSeek added in `src/agent.js` (deepseekDraft → chat/completions,
  model `deepseek-v4-flash` default). VPS env AGENT_PRIMARY_PROVIDER +
  TANTRA_STUDIO_AGENT_PRIMARY_PROVIDER both set to deepseek.
- Webhook receive: GET/POST `/webhooks/whatsapp` in server.js. hub.challenge
  verify token = TANTRA_STUDIO_WEBHOOK_VERIFY_TOKEN (VPS value 64 chars:
  a3b0efb15e1e5099268b3e7f55e413a69c488e64ac943d4460a9d6d7e0e9a13e).
  IMPORTANT: Coolify env list truncates long values (~56 chars) — read the full
  value from the running container (`docker exec ... echo $VAR`) before testing.
- Auth-gate bug fixed (ca7478e): GET /webhooks/whatsapp was forbidden by the
  supabase GET auth gate because only the POST gate exempted `/webhooks/`.
  Fix: exempt `path.startsWith('/webhooks/')` on BOTH method gates.

## Onboarding lanes (who becomes what)

- **Clients**: public inquiry form → POST `/api/public/onboarding` → client
  record (no auth, booking intent). src/public-onboarding.js normalizePublicOnboarding.
- **Practitioners (tantra master/healer)**: admin creates invite → `/invite?token=`
  → Supabase Google OAuth (`supabaseGoogleOAuthUrl`, /auth/callback) → practitioner
  profile. Invite-gated; no public "become a practitioner" button.
- **Sign-in button EXISTS**: app.tantrastudio.app root (app/home-redirect.tsx)
  shows "Sign in with Google" for logged-out users. The public site
  (tantrastudio.app) deliberately has none — anonymous brand by design.
- **Gap**: inbound WhatsApp currently upserts a thread + draft but does NOT
  classify practitioner-vs-client. handleInboundWhatsApp (server.js:338) only
  triggers lead automation if client source matches
  `tantra_massage_question|website_route`.

## Meta credential verification technique

Found in Doppler api_keys **dev**: WHATSAPP_NETLIFY_BOT_WHATSAPP_ACCESS_TOKEN
(204 chars) + PHONE_NUMBER_ID. Verified via
`curl "https://graph.facebook.com/v25.0/<ID>?access_token=<TOKEN>"` → bound to
`+1 305-680-6122 "ShahdagFix"`, code_verification_status EXPIRED. Legacy bot,
NOT usable for tantra. Doppler CLI: `secrets get --format json / --only-names`
silently empty; use `secrets download -p api_keys -c dev --format json --no-file`.

## Setup helper

`manager/scripts/setup-whatsapp-live.sh` — tests token vs Meta, writes Doppler
api_keys prd, syncs Coolify env (both plain + TANTRA_STUDIO_ prefixed variants),
flips send mode live, redeploys. Run after Meta app creation:
`bash setup-whatsapp-live.sh <ACCESS_TOKEN> <PHONE_NUMBER_ID> [META_APP_SECRET]`
