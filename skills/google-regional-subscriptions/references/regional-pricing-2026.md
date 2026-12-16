# Regional pricing & account landscape (verified June-Aug 2026)

## Verified prices (Brave search, Aug 2026)
- YouTube Premium US (after June 2026 hike): individual $15.99, family $26.99 (up to 6 users), student $8.99. Apple App Store US family: $34.99 (Apple markup ~$8/mo).
- YouTube Premium Indonesia: individual IDR 69,000 (~$4.25), family IDR 139,000 (~$8.50), student IDR 41,500. Recent hike moved single from 59,000 → 69,000 IDR.
- Google AI Plus / Google One AI Premium (2TB + Gemini + YouTube Premium benefit — benefit is INDIVIDUAL only, not shared to family): US $19.99; Indonesia Rp 309,000 (Gizmologi via App Store) to Rp 430,000 (industry.co.id); Turkey 359.99 TL (~$9) after the Aug 11 2026 hike from 204.99 TL.
- Google One storage, Turkey: 2TB 204.99 TL (~$5-6/mo); 100GB ~₺2.99 (Turkey is the cheapest country for Google One in 2026).
- Indonesia YouTube accepted payment methods: GoPay, DANA, ShopeePay, OVO, QRIS, or a local credit card (per r/bali) — no Indonesian card required for e-wallets.

## Max's account landscape (as of Aug 2026)
- Main Gmail (max.petrusenko@gmail.com, gws): FOUR payments profiles on one account — US (3336-8030-1194), Türkiye (6438-2322-6343), Ukraine (8187-2941-0294), Indonesia (3012-6489-9379, selected for GoPay). Multi-profile setup is a verification trigger; keep country-sensitive purchases on the matching profile or a dedicated account.
- Turkish Gmail (max.petrusenko.turkey@gmail.com, gog): Turkish-region account — use for cheap Turkish Google One storage / AI Plus; keep separate from the family-plan decision.
- YouTube family group lives on the MAIN account, billed through Apple: US Family $34.99/mo, expires Sep 4 2026. Members: Val, Artur, Ksinai — all physically in the USA.
- Decision reached Aug 2026: keep the US family plan (family geography wins); cancel the Apple sub; rebuy direct from Google web at $26.99 using a US VPN for the manager's checkout; do NOT switch to the Indonesian plan while the family is US-based. If everyone later moves to Indonesia, switch once — members are locked out of re-joining another family for 12 months.

## Reddit status (Aug 2026)
- r/Jakarta + r/indonesia: "create a new Google account with Indonesian region, add Google Pay info on that account" — the endorsed method for Indonesian plans.
- r/bali: for YouTube Premium in Bali, only GoPay/DANA/ShopeePay or a local card is accepted.
- Turkey & Argentina: gift-card payment dead for NEW YouTube signups; local cards required; mass cancellations for IP mismatch.
- r/accountsharing family groups: scam/instability risk, manager-controlled, ToS violation — avoid for Max.

## Tooling notes
- Reddit JSON API (www.reddit.com AND old.reddit.com) is blocked from Max's Bali IP — returns non-JSON block pages. Use Brave search (`~/.hermes/scripts/brave-key next` for the key) with site:reddit.com queries; the result descriptions often contain the answer.
- Brave key invocation: KEY=$($HOME/.hermes/scripts/brave-key next | tail -1); then curl the Brave web search API with X-Subscription-Token.
