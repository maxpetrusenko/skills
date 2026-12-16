# Static marketing site (tantrastudio.app) deploy gotchas

Hard-won lessons from fixing the mobile menu / chat / card-pricing on the static site.

## Cloudflare Pages caches assets 4h
- CSS/JS served with `cache-control: public, max-age=14400` (4h). HTML is `max-age:0`.
- So CSS/JS changes **will not reach the user's phone for hours** (iOS Safari disk cache) unless you **bump the URL with `?v=N`** on the `<link>`/`<script>` in every page. Increment the version each deploy.
- A `site/_headers` override does NOT work here (tested: still 14400). Rely on the URL version bump, not the headers file.
- Multiple assets each need their own version: `site.css`, `chat.css`, `chat.js`.

## Mobile nav lives in TWO places
- Light-theme pages link `site/assets/site.css`.
- Dark self-contained pages (e.g. `sessions/tantra-for-women.html`) have their own inline `<style>` and do NOT link site.css. Any nav/CSS fix must be applied to BOTH.
- Important: the light theme nav is inside `@media (max-width:900px)` in site.css; the dark themes are one long minified line.

## Mobile hamburger accordion submenu clipping (classic bug)
- The expanded `.drop-menu` inherits the desktop rule `transform:translateX(-50%); left:50%; width:320px` even after the mobile block sets `position:static` — because a transform still shifts a static element (measured left came out ~-144px on a 390px screen).
- Fix: in the mobile block reset `transform:none!important; left:auto; right:auto; top:auto; bottom:auto; width:auto; margin:0`.
- ALSO override the higher-specificity desktop rule `.nav-drop:hover .drop-menu, .nav-drop:focus-within .drop-menu` with `transform:none!important; left:auto` — otherwise tapping the accordion row (puts it in :focus-within/:hover) re-applies the transform.
- Apply the same reset to the dark self-contained pages' inline `@media(max-width:900px)` block.

## Chat widget FAB overlaps input on iOS
- `.chat-toggle` FAB and `.chat-panel` are both `z-index:900`, fixed bottom-right.
- Hide the launcher when the panel opens so it doesn't intercept taps on the input/send zone: in chat.js `open()` set `toggle.style.display='none'`; restore `toggle.style.display=''` in `close()`. The panel already has its own close button.
- Guard both with `if (toggle.style)` — the `public-chat-slice1.test.mjs` unit test drives chat.js with a FakeElement mock that has no `.style` property (else TypeError 'Cannot set properties of undefined').

## Card-pricing gate is a HARD gate
- `site-tools/check-card-pricing.py` (wired into publish-site.yml) rejects any element with `class="card-link"` (e.g. `Read →`, `Details →`, `City guide →`) and requires the card to show the private-pricing disclaimer: `<p class="price-disclaimer">Pricing varies by practitioner and is confirmed privately with you.</p>`.
- Never re-introduce pricing CTAs on cards.

## Cross-lane regression risk
- Course-lane commits (`feat(course)` / member-area work) are sometimes branched from a stale point and re-merge OLD marketing files, silently reverting standing rules (Blog label → Journal, card-link CTAs) and breaking the gate.
- After rebasing/deploying, run the static gates (`python3 site-tools/check-card-pricing.py`, `check-jsonld.py`, `validate-site.py`, `check-analytics-wiring.py`) before pushing to catch this.
- Blog is canonical, not Journal. Pricing stays private on cards (confirmed with the practitioner privately).
