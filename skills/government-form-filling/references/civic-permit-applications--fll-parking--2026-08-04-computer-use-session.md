# FLL Resident Parking — 2026-08-04 computer-use session (Tesla + Prius)

Companion to the `fll-resident-parking-renewal` packet skill and this umbrella's other
FLL parking references. This file is the 2026-08-04 resume state after Max asked to
"apply parking for fll resident for tesla and prius using computer use".

## New registrations (both fresh, verified via tesseract OCR on 2026-08-04)

Copied into packet `/Users/maxpetrusenko/Documents/Max/Car/FLL-resident-rate-Tesla-2026-packet`:

- `tesla_registration_2026-2027_RPDT79.jpg` — plate RPDT79, 2024 TESLA (VIN 7SAYGDED2RF093347),
  owners VALERIIA ARTUROVNA MURADIAN + MAKSYM PETRUSENKO, issued 07/20/2026,
  expires 09/25/2027, 917 SW 18TH CT FORT LAUDERDALE FL 33315. ~1.65 MB.
- `prius_registration_2026-2027_49AAZB.jpg` — plate 49AAZB, 2015 TOYOTA (VIN JTDKN3DU3F0425004),
  MAKSYM PETRUSENKO, issued 07/20/2026, expires 07/23/2027, same address. ~1.62 MB.

Both under the T2 portal 3072 KB upload cap. Address matches driver's license.

## Email thread state

Thread `19e3b0d73f450580`. City reply (Jihan Escobar-King, 5/18/2026) to the original
status-check email confirms: RPDT79 approved since 11/12/2024, 49AAZB account-updated
6/17/2025; program is ANNUAL, reapply required; required docs = DL + vehicle registration
+ property tax bill or warranty deed (utility bills rejected); address must match on all.
The reply did NOT answer the two-vehicle question (one request vs separate requests vs
staff update). Portal supports first + optional second/third/fourth registration uploads,
so one application with Tesla first + Prius second is the intended path.

## Portal / computer-use findings (2026-08-04)

- T2 portal: `https://fortlauderdaleparking.t2hosted.com/appreqs/index.aspx` (redirects to
  `/cmn/auth.aspx` login when logged out). Guest login page: `/cmn/auth_guest.aspx`.
- Brave cookie import for `fortlauderdaleparking.t2hosted.com` = 0 cookies. Not logged in
  headless or in Brave.
- Brave Default profile `Login Data` has a saved T2 login (max.petrusenko@gmail.com under
  `/cmn/newuser.aspx`), but the encrypted password blob decrypts to garbage under every
  Safe Storage key / PBKDF2 variant — the Keychain Safe Storage key rotated. Do NOT retry
  decryption; rely on Brave's native autofill instead.
- `computer_use` tool was NOT loaded this session: cua-driver symlink
  `~/.hermes/skills/cua-driver` pointed at `/Users/maxsmacmini/...` which does not exist on
  this host. Fix: `hermes computer-use install` (installs to `~/.local/bin/cua-driver`).
  Daemon: `cua-driver serve --socket ~/Library/Caches/cua-driver/cua-driver.sock`.
  Drive directly: `cua-driver call <tool> '{"json"}'` — works without a session reset.
- Screen Recording TCC grant is REQUIRED for screenshots/coordinate clicks and is not
  grantable programmatically; user must toggle System Settings > Privacy & Security >
  Screen Recording (for CuaDriver and/or VS Code). Accessibility is granted.
- AXPress on text fields fails (-25202). osascript navigation worked (Accessibility only):
  `tell application "Brave Browser" to activate`, `keystroke "l" using command down`,
  keystroke the URL, `key code 36`. This landed Brave on the auth.aspx login page.
- AX tree via `cua-driver call get_window_state '{"pid": <brave-pid>, "window_id": <id>}'`
  shows login fields; snapshot tokens are per-(pid, window_id) and go stale — re-snapshot
  before every click.

## Resume checklist (next session)

1. Read this file + packet README; update `README_status.txt` (was NOT updated same-turn
   in the 2026-08-04 run — the two new registration filenames are the missing change).
2. Either (a) user grants Screen Recording, then cua-driver can screenshot/coordinate-click;
   or (b) user clicks the Email field in Brave so the saved T2 credential autofills; or
   (c) user provides T2 password for AX-layer typing. Final submit was NOT touched.
3. After login: application form (documentation.aspx) → phone (user profile: 786-543-6688)
   → DL upload (`driver_license.jpg`) → proof of residence
   (`warranty_deed_accepted_owner_proof.pdf`) → First registration = Tesla
   (`tesla_registration_2026-2027_RPDT79.jpg`) → second registration = Prius
   (`prius_registration_2026-2027_49AAZB.jpg`) → Submit → verify confirmation page/email
   before claiming completion.
