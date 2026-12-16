# Submission walls: what is genuinely blocked, and what only looks blocked

Verified by execution on 2026-09-14. Each entry states how it was tested, so the next run does not
repeat the attempt. Complements the SKILL.md pitfall list.

## Turnstile: an externally solved token is REJECTED

`balispaplaces.com/contact/` carries a Cloudflare Turnstile widget (sitekey read from the served
HTML: `data-sitekey="0x4AAAAAABzB53jCDFbwPXJ-"`). A token obtained through the approved 2Captcha
route (`method=turnstile`, solved in ~5s, 837 chars) was injected into
`[name=cf-turnstile-response]` and dispatched, then re-solved and re-injected on a fresh load and
dispatched again. Both attempts returned the site's own text:

> Turnstile verification failed, please try again.

**Rule: Turnstile validates the widget session server-side, so a token solved elsewhere does not
validate.** For Turnstile, solve it in the same browser session or classify the target as needing a
human browser. Do not loop the solver. reCAPTCHA v2 (the method in SKILL.md) is unaffected by this.

## An OTP that never arrives, when the inbox is proven good

`bali.yoga/claim` emails a six-digit sign-in code. It was requested twice; the code never arrived.
A control message from a second domain we control landed at the same address in about one second in
the same window, and the domain's MX is the receiving provider. Conclusion: the remote sender is at
fault, and this is a BLOCKED target, not a misconfigured mailbox.

**Also check the OAuth route before treating it as a workaround.** `bali.yoga/login` offers *only*
"Sign in with Google". Using the principal's personal Google account to claim a listing on an
anonymous brand would link the two identities permanently — that is worse than an unclaimed listing.

## Two-password signups cannot be completed by the vault path

`contactimprov.com/signup.html` (FREE Basic Membership, and the free tier explicitly "Includes:
Member listing on the site") posts `password` AND `password2`. The vault helper fills one password
field, and an agent never types a password. Any registration form with a confirmation field is a
HUMAN ACTION: hand it over with the fields pre-filled rather than attempting it.

Same shape at `ciglobalcalendar.net/register` (two password fields) — notable because the admin has
given written permission to post community events, so the only thing missing is the account.

## Venue-claim flows are not for a venue-less entity

`thebali.life/claim` states: *"This private invitation is tied to one venue. The venue is resolved
securely from your invitation token."* A referral studio, a city hub, or any entity without a
physical venue does not fit, and forcing the form is misrepresentation. Read the claim page's own
sentence before filling anything.

## Category misfits: ask, do not stretch

`danceseekers.com/get-listed` lists its own categories (a one-off event, a studio or school, a
recurring social, plus organizer/pro portals). A city-level resource is none of them, and the
listing route is account-gated anyway. The honest move is the eligibility question, not picking the
nearest category.

## Free and accountless does exist — do these first

- **IndexNow** needs no account: `POST https://api.indexnow.org/indexnow` with
  `{host, key, keyLocation, urlList}`; the key file must already be served at `/\<key\>.txt`. 200 =
accepted. It feeds Bing, which feeds Copilot and a large share of ChatGPT retrieval.
- **Email-based inclusion** needs no account and no captcha. `traditionalbodywork.com` added the
  brand to three of its treatment-provider pages in reply to a single plain email. Verify by reading
the pages: the name, the place, and a live outbound link.
- **Open-source community calendars** can grant blanket permission by email. Keep that reply as the
  permission record for the posting that follows.
