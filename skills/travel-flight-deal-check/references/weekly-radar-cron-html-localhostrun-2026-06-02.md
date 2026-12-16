# Weekly radar cron: Google Flight Deals + HTML artifact + localhost.run (2026-06-02)

Session pattern from a successful scheduled weekly family travel radar run.

## What worked

- Google Flight Deals Beta was enough for broad weekly deal discovery when no exact trip was specified.
- Start at `https://www.google.com/travel/flights/deals`, dismiss the beta modal, then use the origin combobox to rotate origins:
  - South Florida default card set loaded as Miami region and included MIA/FLL.
  - Switching to `Austin` produced AUS cards.
  - Switching to `New York` produced JFK/EWR/LGA positioning cards.
  - Switching to `Los Angeles` produced LAX positioning cards.
- The accessible card/link text contained the useful fields needed for the digest:
  - destination, percent less than usual, dates, current price, usual price, airline, stops, duration, route, and a Google Flights deep link.
- Fast DOM extraction in browser console:

```js
Array.from(document.querySelectorAll('a'))
  .map(a => ({ href: a.href, text: a.innerText }))
  .filter(x => x.text.includes('Current price'))
  .slice(0, 40)
```

## Deal-selection heuristics that improved output

- Do not rank purely by percent-off. Promote deals that are actually usable for Max + wife + Theo:
  - nonstop or sane one-stop;
  - meaningful destination, not just a cheap airport;
  - reasonable family timing/hassle;
  - clear bag/fee caveats for Allegiant/Breeze/ULCC-like fares.
- For family totals, multiply Google Flight Deals per-person card price by 3 and label as base estimate unless checkout was verified for 3 passengers.
- For positioning deals, keep the Google percent-off math but explicitly say whether positioning probably eats the savings.
- If Middle East/war-sensitive cards appear but the run has enough safer alternatives, skipping them is better than recommending a risk-adjusted family trip without doing the official alert deep dive.

## HTML + delivery pattern

- A mobile-first static HTML artifact is useful when there are 6+ findings and a comparison table helps.
- Include:
  - top-summary cards;
  - deal cards with current/typical/savings/verdict;
  - Google search links and baggage-policy links;
  - a compact desktop table;
  - card/points and source-caution footer.
- If a prompt says both “send Telegram” and the cron delivery contract says final response is auto-delivered/no send_message, obey the cron delivery contract. Put the phone-glance digest and verified artifact URL directly in the final response.

## Temporary hosting details

- When `cloudflared` is unavailable, the temporary-subdomain-hosting fallback works:
  - serve the artifact with `python3 -m http.server PORT --bind 127.0.0.1`;
  - run localhost.run with `ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -o ExitOnForwardFailure=yes -R 80:127.0.0.1:PORT nokey@localhost.run`;
  - parse the emitted `https://<id>.lhr.life` host;
  - verify the exact `/index.html` path and a content needle;
  - persist `~/.hermes/tmp-hosts/<name>/state.json` with server/tunnel PIDs and schedule cleanup.

## Example high-signal deals from the run

- AUS–YYZ: $267 pp vs $562 usual, nonstop, 52% off — best balanced home-origin family deal.
- AUS–NAN: $799 pp vs $1,448 usual, Fiji Airways one-stop, 45% off — strong Pacific long-haul with no Middle East airspace concern.
- JFK–FAE: $417 pp vs $942 usual, Icelandair one-stop, 56% off — rare deal but only worth positioning if NYC logistics are sane.
