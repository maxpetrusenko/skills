# TidyCal Booking Types + X Profile Link (2026-08-06)

## Booking types created (verified live)

| Type | URL | Duration | Price | Notes |
|------|-----|----------|-------|-------|
| AI Consulting Session | https://tidycal.com/agentpersona/ai-consulting | 60 min | $150.00 | Stripe per-booking |
| AI Consulting Intro Call | https://tidycal.com/agentpersona/ai-consulting-intro | 15 min | $1.00 | Google Meet; Max approved keeping $1 instead of Free |

General booking page: https://tidycal.com/agentpersona (used for the /links "Book a call" tile so visitors pick intro or paid).

## Driving the TidyCal dashboard (TCC workaround)

macOS Screen Recording (TCC) blocks visual confirmation, so we drive Brave via:

- `peekaboo app switch --to "Brave Browser"` + coordinate clicks/typing
  (`peekaboo click --app "Brave Browser" --coords X,Y`,
  `peekaboo type "..." --delay 15`, `peekaboo hotkey --keys "cmd a"`)
- `osascript` for deterministic tab navigation:
  `tell application "Brave Browser" to open location "URL"` and
  `set active tab index of front window to N`

### Pitfalls hit (all real, all cost time)

1. **Coordinates drift when the page layout shifts** (banner, modals, zoom).
   Re-capture the AX tree before every click; never reuse stale coords from a
   previous capture. The AX tree shows absolute bounds; compute centers.
2. **The AX tree lies about price incrementors** — shows "0" when $150 is
   saved. ALWAYS verify via the public URL (browser_navigate or curl), never
   the dashboard.
3. **Tab switches kill unsaved modal state** — if the active tab jumps (user
   switches, or an AppleScript `open location` lands elsewhere), an open
   "New booking type" / "Edit profile" modal CLOSES and loses input. Do the
   whole click → type → save sequence in ONE terminal call with sleeps.
4. **New booking type flow**: New booking type → "1:1 One-on-one meetings" →
   Basics tab (title/slug/description) → duration buttons → location dropdown.
   Save at top-right (~1423,196 when modal open). "Booking type saved
   successfully!" toast confirms.
5. **Settings URL guessing 404s**: `/dashboard/settings/calendar` and
   `/dashboard/settings` are not routes; use `/dashboard` and navigate via
   sidebar links (Integrations / Settings).

## X profile link (petrusenko_max)

- X profile website field shows a **t.co shortlink** in the DOM
  (e.g. `https://t.co/rWvj8YDzx2`). Resolve with
  `curl -sI "https://t.co/..." | grep -i location` to confirm the real
  destination (it resolved to the intro call).
- bird has NO profile-edit command (`bird --help` lists tweet/reply/read/
  search/like/follow/etc. — no profile/bio/website). Profile edits are browser
  only: x.com/petrusenko_max → Edit profile → Website field → Save.
- **Profile save got LOST when the tab jumped mid-edit** (the modal closed
  without saving). After any save attempt, re-open the profile tab and verify
  the website field actually shows the new value — don't trust that the modal
  Save click landed.
- Edit profile modal coordinates (75% zoom Brave, 1512x859 window): Save at
  (929,296), Website field at (649,696). Re-capture each time — the modal
  re-renders at different y-offsets between opens.
- The links page (`/links`) is the hub; keep the "Book a call" tile pointed at
  the TidyCal general page so X bio website field → /links → booking all flow.
- 2026-08-06 final state: X profile website = "Lets talk:" → t.co → intro call;
  /links "Book a call" tile → tidycal.com/agentpersona general page (live in
  production via cherry-pick 222f9e8).
