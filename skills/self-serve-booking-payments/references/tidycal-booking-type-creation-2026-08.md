# TidyCal Booking-Type Creation via AX Automation (2026-08-06)

Worked example: creating "AI Consulting Session" ($150, 60 min) and
"AI Consulting Intro Call" ($1, 15 min) on `tidycal.com/agentpersona`
for maxpetrusenko.com. All driving happened through AX-tree coordinate
automation (peekaboo + AppleScript tab management on Brave, PID/window
fixed) because TCC Screen Recording blocks visual capture. Verified via
the PUBLIC booking page with `browser_navigate`, never the dashboard AX
tree alone.

## Key quirks (learned the hard way)

1. **New booking types DEFAULT to "Per booking $1.00", not Free.** The
   Basics form has no pricing field; pricing lives under the
   "Pricing & Subscriptions" tab. If you create a "free" intro type and
   never touch pricing, the public page shows `$1.00`. Fixing later
   requires editing the type → Pricing & Subscriptions tab → select the
   "Free" radio (radios stack vertically: Free top ≈ y285, Per booking
   ≈ y305, Subscription ≈ y325 within the group band). Confirm Max's
   call before changing — he may actually WANT the $1 default (it
   filters tire-kickers and he approved keeping it).
2. **Dashboard AX labels lie about money.** The price incrementor can
   read "0" in the AX tree while the saved value is $150.00. Always
   verify pricing/duration on the public URL:
   `https://tidycal.com/<account>/<slug>` via `browser_navigate` — it
   renders Title, Price, Duration, description, and availability truth.
3. **Form layout shifts between captures.** The Agency-trial banner and
   modal render can move fields ~30-40px vertically between AX snapshots
   (e.g. duration buttons at y681 in one capture, y645 in the next).
   Re-capture immediately before every coordinate click; never reuse
   coordinates from an earlier capture.
4. **Location default is "None"**; for video calls open the Location
   popup and pick "Google Meet" — AX shows "Google Meet (default)" when
   set.
5. **Slug is free-form**: after the account prefix the URL field takes
   the slug; `ai-consulting-intro` worked directly.

## Repeatable sequence (peekaboo/AppleScript lane)

1. Find the TidyCal dashboard tab in Brave (AppleScript loop over tabs
   matching `booking-types` or `tidycal`), activate it. Keep
   `pid`/`window_id` fixed for captures (Brave PID 1171, window 68 in
   the worked example — re-derive per session).
2. `New booking type` (top right) → `1:1 One-on-one meetings`.
3. Fill Basics: title, slug, description (click field, then
   `peekaboo type` with linear delay).
4. Set duration via the 15/45/60/Custom buttons; set Location → Google
   Meet.
5. For PAID types: Save first, then open the type → Pricing &
   Subscriptions → "Per booking" radio → set amount via incrementor.
   For the $1 default: do nothing, it already is $1.
6. Click Save (top-right of modal), wait for
   "Booking type saved successfully!" toast in the AX tree.
7. **Verify on the public page** with `browser_navigate` to
   `https://tidycal.com/agentpersona/<slug>` — confirm title, price,
   duration, description, and that today's slots are bookable.

## Publishing the booking link to Max's X profile

- X profile edits are BROWSER-LANE only: `bird` has no profile-edit
  command, and the X profile-update endpoint is OAuth1-only while `xurl`
  is OAuth2 — neither tool can set the website/bio fields.
- Drive the logged-in profile (`x.com/petrusenko_max` → "Edit profile"
  → Website field → cmd+a → type URL → Save) with the same peekaboo /
  AppleScript AX automation. Own-profile detection: page shows "Edit
  profile"; someone else's shows "Follow". Verify account with
  `bird --chrome-profile 'Profile 2' whoami` first.
- **Pitfall: switching tabs closes the unsaved edit modal silently.**
  Do click → type → Save in ONE uninterrupted terminal call; a capture
  between type and Save can itself shift focus and discard the edit.
  After any interruption, re-verify the live profile before retrying.
- Verify the live profile read-only via `browser_navigate` to the public
  URL — the profile renders for logged-out viewers too, and the website
  link appears in the DOM as a `t.co` shortlink (NOT the tidycal.com
  URL). Resolve it: `curl -sI https://t.co/<id> | grep -i ^location`.
- AX link labels truncate ("tidycal.com/agentpersona/a…") — read the
  full href from the DOM or resolve the t.co link; never trust the
  truncated AX label.
- Max approved the $1 intro call as his profile CTA (2026-08-06): bio
  "Senior AI Systems | Forward Deployed Engineer | Full-Stack | Backend
  Engineer | Ex-US Treasury...", website "Lets talk:" →
  tidycal.com/agentpersona/ai-consulting-intro.

## Environment notes

- TCC blocks screen capture; AX tree (`computer_use` capture
  mode=ax / peekaboo) is the only visual signal. Browser-based
  verification (`browser_navigate`) is exempt and is the source of truth
  for user-visible state.
- The 15/30/60 Minute Meeting legacy types on this account predate this
  work and show "Disabled" — don't touch them unless asked.
- Booking page links on X profiles render as `t.co` shortlinks in the
  DOM; resolve with `curl -sI <t.co-url> | grep -i location` to confirm
  the destination.
