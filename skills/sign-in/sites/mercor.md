# mercor (Okta FastPass -> Studio)

- Host: uniclaw, Chrome Profile 1.
- Start: https://c-mercor.okta.com/ (do not reuse pasted /oauth2/v1/authorize links; single-use PKCE).
- Window: use the Profile 1 window whose first tab is the Okta page (Max's dedicated window). Do the Okta step in that first tab and click the "launch app Studio" tile from the dashboard there. Open a new window only when no window has Okta as its first tab. Never reload, close or re-order its other tabs.
- Okta screen: click "Sign in with Okta FastPass". Max sees the push in the Okta app; send no Telegram or other notification. After the push is sent, wait for Max up to 5 minutes per push, reading the page every 5 seconds. Resend only when the page says the push expired, at most 3 pushes in all, each with its own 5 minute wait. Never close the window or report early; on a full timeout leave it open and report needs_human. Do not run studio-ping (it is silent now, and only logs).
- Okta dashboard: click the "Studio" app tile. It may open a new tab; follow it.
- Studio sign-in: click the email field, pick the saved email + password from the browser autofill dropdown, click Sign in. Autofill only, never type the password; no dropdown -> needs_human (Max 2026-11-27).
- Done when the Studio dashboard (tasks/worlds view) is visible.
- Auto: uniclaw ~/.agent-fleet/bin/johto_studio_session.py runs this when Studio is signed out and nothing is active; outbox kinds studio_signin_push (the one ping) and studio_signin_failed.
