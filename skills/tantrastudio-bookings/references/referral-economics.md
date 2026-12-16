# Referral economics (agreed model — supersedes older splits)

## The fee
- **Fee = the greater of $50 or 20% of the session price.** Applies to every modality,
  including non-sexual practices (Access Bars, shibari) — do not invent a cheaper tier
  for those; the coordination work is identical.
- **$50 is the OWNER's fee floor, not the client's price floor.** Set the minimum CLIENT
  session rate around $150 so the fee never swallows the whole booking.
- **No degression on premium bookings.** Premium clients are the least price-sensitive;
  keep the flat 20% above the $50 floor unless clients are actually observed routing
  direct to practitioners.
- **Supersedes** the fixed $50-for-$200+ / $20-under-$200 fee, the 10% long-term-package
  split, and an interim flat-25% rate. If another surface (an agent skill, a public page,
  a chat script) still quotes one of those, that surface is STALE — this file wins, and
  the stale surface should be corrected when next touched.
- **The package ladder Max restated most recently: 20% under $500, 15% for multi-session
  packages of $500+, floor $15.** Treat it as the current statement and the flat
  20%/$50-floor above as the earlier one for the package case specifically; the two only
  differ on bundles and cheap first sessions. Do not re-derive it in code — keep the
  schedule as DATA on the profile (`partnershipTerms`) and keep it out of any surface that
  prints client-facing prices, so a pricing change is one row, not a deploy.

## How it is presented to clients
- **One client-facing price.** The studio site publishes practitioner rates, so never
  stack a visible $50 on top of a published rate: the client sees the gap and books the
  practitioner directly, cutting the studio out. Quote ONE studio price with the fee
  already inside it.
- Disclosing that the studio charges a referral fee is SAFER than hiding it (consumer-
  protection / FTC exposure). State the model plainly; confirm exact numbers in the
  private thread.
- The public onboarding page discloses that a referral fee exists WITHOUT printing the
  numbers.

## The practitioner invite / referral program (built: `src/referrals.js`)

This is a separate thing from the studio's fee above — it is practitioner-to-practitioner
invites. Max's rule set, in the order it matters:

- **Only an ACTIVE practitioner gets an invite**. Gate the button AND the endpoint on the
  actor's status; an invite path that any signed-in session can call is the bug to look for.
- **The code is a database ROW, not a string.** One row per code carrying the counters the
  studio reads back — issued / signed up / qualified / credits issued / active / redeemed —
  so "who actually brings people" is answerable without a spreadsheet.
- **Two-sided reward: both sides get 10% off their NEXT session.** Inviting another
  practitioner is the trigger to invite, not the trigger to pay.
- **NOTHING PAYS FOR A SIGNUP.** Credits are issued only when the invited practitioner
  delivers their FIRST client session (a session with a real `clientId` and status
  `held`/`completed`), and they are issued `pending`, flipping to `active` only when that
  session is `completed`. A cancelled session pays nothing, and one referral pays once in
  the referred practitioner's lifetime.
- **`pending` must never be spendable** — redemption matches `status === 'active'`, so keep
  the pending state OUT of whatever query spends a credit.
- **Tiers and caps exist deliberately**: 10% for the first few qualified referrals then 15%;
  a cap on how many active referral credits one practitioner can hold; a cap on the credit
  AMOUNT so a large package cannot mint an outsized voucher; a one-year expiry so the
  liability does not sit forever. Answer "make it better than a flat 10%" with these, not
  with a bigger flat number.
- **Refusals are NAMED, never silent**: `code_not_found`, `self_referral`, `code_already_used`,
  `already_referred`, `code_expired`, `already_rewarded`, `session_not_delivered`,
  `max_active_credits`. A silent refusal is indistinguishable from a broken code.
- **BOTH SIDES' CREDITS CARRY THE SAME CODE — SCOPE REDEMPTION BY OWNER.** A redeem-by-code
  lookup with no owner filter retires whichever matching row sits first in the array, so one
  party can spend the other's credit and the behaviour depends on insertion order. Pass the
  redeeming practitioner into redemption and prefer their row, while keeping the no-owner
  path working for legacy rows. When two rows intentionally share one code, ownership is the
  only thing that makes redemption correct.
- **A referral fault must never fail the booking.** Call the service from BOTH mirrors
  (`server.js` and the Next session routes) at create / update / complete, each wrapped in
  try/catch that records an audit row — a session write that dies because a loyalty rule
  choked is worse than a missed credit.
- **Codes are read aloud and typed by hand**: human-readable `NAME-XXXX` from an alphabet
  with no `0/O/1/I/L`, uniqueness checked against the codes already in the store.
- Existing store surface to extend rather than duplicate: `store.data.referrals` and
  `store.data.credits`. Adding a NEW collection means adding it to the store's normalization
  list too, or it is dropped on load.
- **Prove it with your OWN probe, not the implementer's suite.** A worker's green tests are a
  self-report; write a test that drives the public service functions end to end (signup pays
  nothing → unserved session pays nothing → first delivered session mints two pending credits
  at the right percent and cap → completion activates both → each side redeems its OWN row →
  a second session mints nothing). That probe is what caught the shared-code redemption flaw.
