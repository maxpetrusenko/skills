---
name: google-regional-subscriptions
description: Use for Google/YouTube country errors and regional pricing.
---

# Google & YouTube Regional Subscriptions

Troubleshooting and decision-making for Google/YouTube subscriptions when Max's country, payment profiles, or family locations don't line up (YouTube Premium, Google One / AI Plus, Play billing).

## Trigger conditions
- "We couldn't verify your country" or similar country error on YouTube/Google checkout
- Choosing between US / Indonesian / Turkish regional pricing for YouTube Premium, Google One, Google AI Plus
- Setting up or moving a YouTube Family group
- Adding e-wallet payments (GoPay/DANA/ShopeePay/OVO/QRIS) for Google services
- Questions about Apple-billed vs Google-billed subscriptions

## Core mechanics (durable rules)
1. YouTube Premium country = IP country at signup, and must match the payments profile country. "We couldn't verify your country" = mismatch between current IP and the account/payment-profile country (or an active VPN with the wrong geo).
2. Family plan geography: ALL members must physically reside in the manager's country. Verified by IP at invite acceptance and re-verified periodically; a member whose IP doesn't match gets blocked or kicked. Members can only switch families once per 12 months, and a manager account cannot join another family while managing one.
3. The correct plan structure follows where the FAMILY lives, not where the manager travels. Family in US + manager abroad = keep the US plan; the manager uses a US VPN only for signup/renewal/management actions — defensible because the account and card are genuinely US.
4. iOS apps force Apple billing for in-app subscriptions: e-wallets (GoPay etc.) NEVER appear in the iOS YouTube app. E-wallet checkout only works on the web (youtube.com/premium) or Android. There is no Play Store app on iPhone; Google payment methods live at payments.google.com.
5. Apple-billed plans carry a markup vs Google direct (US family $34.99 Apple vs $26.99 Google), and an ACTIVE Apple sub blocks starting a Google-billed plan until the Apple period ends — even after canceling.
6. Multiple country payments profiles on one Google account (US/TR/UA/ID) make Google's verification suspicious. Cleanest fix for a country-locked purchase: a dedicated Google account born in the target country (r/Jakarta-endorsed).
7. Regional VPN arbitrage (Turkey/Argentina/etc.) is mostly dead for NEW signups (local cards required) and gets canceled by periodic re-verification when the user's real IP is elsewhere. Only pick a country the user actually resides in.

## Diagnostic workflow
1. Check real IP + geo: `curl -s https://ipinfo.io/json` (city/country/ISP). Or run scripts/geo_check.sh.
2. Detect active VPN: `ifconfig | grep -E '^(utun|tun|tap|ppp)'` plus `ps aux | grep -iE 'nordvpn|tailscale|openvpn|wireguard|mullvad|protonvpn'`. CAUTION: NordVPN's privileged helper runs even when disconnected — a process listing alone does NOT prove a tunnel; the ipinfo country is the source of truth.
3. Inspect payments profiles at payments.google.com (one Google account can hold multiple country profiles; select the one matching the IP country).
4. Determine how the current sub is billed: YouTube app → Paid memberships shows "Billed through Apple" vs "Billed through Google".
5. Verify CURRENT prices with Brave search before advising — they change often (US family hit $26.99 June 2026; ID single 59k→69k, family 139k IDR). See references/regional-pricing-2026.md.
6. Recommend structure by family geography first, then optimize billing within that country (drop Apple, buy direct from Google web).

## Pitfalls
- Generic "turn off VPN" advice is only right when targeting the IP's own country. If the target plan country differs from the physical IP (e.g. US plan from Bali), VPN ON for the signup is the correct move.
- Don't disband an existing family group casually: members are locked out of joining another family for 12 months.
- Family members' payments profile country does NOT block joining; their physical IP does.
- Reddit's JSON API (www and old.reddit) is blocked from Max's Bali IP — use Brave search with site:reddit.com queries instead and read the result descriptions; they often contain the answer.

## Files
- references/regional-pricing-2026.md — verified June-Aug 2026 prices, Max's account landscape, Reddit status notes
- scripts/geo_check.sh — IP + VPN diagnostic probe
