# X Premium cancellation and CAPTCHA answer-relay, 2026-05-07/08

Context: @maxsagent was suspended, X Premium still active. Max asked to cancel the subscription after filing/attempting the appeal.

Useful findings:

- X Help says Premium cancellation is managed from the platform where the subscription was purchased, and web subscriptions go through X settings / Stripe. Premium features expire at the end of the paid billing cycle; cancellation does not refund already-paid amounts.
- On suspended accounts, X still exposes Premium settings in read-only account state.
- The reliable browser path was:
  1. Headed gstack, logged in as @maxsagent.
  2. `https://x.com/i/premium`
  3. Click `Manage your subscription`.
  4. On `https://x.com/settings/subscription`, use `Update billing information` if `Cancel subscription` routes to `Something went wrong`.
  5. Stripe Billing Portal opens. It may already reflect cancellation.
- In this session, `Cancel subscription` on X went to `https://x.com/settings/subscription/manage` and rendered: `Something went wrong, but don’t fret — it’s not your fault.` The network showed `ManageSubscriptionFlowQuery` 200 but a product-details GraphQL 404. Do not stop there.
- `Update billing information` created a Stripe portal URL via `useCreateStripePortalUrlMutation` and opened `https://billing.stripe.com/p/session/live_...`.
- Stripe portal proof of cancellation:
  - Page text: `Current subscription`, `Cancels May 24`, `X Premium`, `$4.00 per month`, `Your service will end on May 24, 2026.`
  - The primary reversal action became `Don't cancel subscription`. That means cancellation is already active. Do not click it.
- Stripe portal displayed personal billing info and card last4. Redact these in final reports unless needed; do not paste full session URLs unnecessarily because they are live billing portal links.

CAPTCHA handoff refinement:

- For X/Arkose-style appeals, Max is willing to act as the human solver by describing the answer/action, e.g. "count the rocks". The agent may display/read the challenge, ask Max for the answer, and click/type the answer in the live browser session.
- Still do not use CAPTCHA-solving farms, token bypasses, or pretend automated CAPTCHA solving is human action.
- Prefer live browser handoff for interactive rotate/drag puzzles; screenshot + Max reply works best for simple count/selection/text-answer challenges.

Verification pattern:

- After cancellation, verify in Stripe by page text, not only by X settings. Success language is `Cancels <date>` plus `Your service will end on <date>` and a reversal action like `Don't cancel subscription`.
- If only X settings says `Active` but Stripe says `Cancels <date>`, report the Stripe cancellation state and paid-through date; X may keep the subscription active until the end of term.
