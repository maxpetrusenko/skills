# Weekly radar: React-combobox origin switch + price-list extraction (2026-06-09)

Session pattern from the 2026-06-09 weekly family travel radar run.

## What worked

- Google Flight Deals Beta loaded clean with US dollars for AUS, FLL, and JFK origin rotations.
- Card extraction snippet (still good) returned destination, percent off, dates, current/usual price, airline, stops, duration, and route in one pass per origin.
- Family-of-3 scoring with per-card ULCC caveat block kept the digest honest: AUS-ATL $84 pp looks great until you add Frontier seats+bags for 3 (~$150–240+).
- Best balanced AUS deal this week: **AUS-YYZ $281 pp nonstop 3h25, 49% off** — first time YYZ has surfaced as a nonstop in recent scans.
- AUS-NAN $799 pp / Fiji Airways 1-stop was the cleanest Pacific long-haul (no Middle East exposure).
- JFK-FAE $417 pp (Icelandair via KEF, 9h15) was the killer positioning play at 57% off — only worth it with cheap positioning, but it beat JFK-AUH $682 (Gulf) and JFK-IPC $1,235 (26h+) on family-usability grounds.

## Google Flight Deals Beta origin-switch quirk (new on 2026-06-09)

The combobox in the origin slot is a React-controlled input. `browser_click` + `browser_type` to type a new airport code **sometimes does not fire React's `onChange`**, so the dropdown never opens, no listbox renders, and Enter silently bounces you back to the previous origin's results. This was reproducible going FLL → JFK on this run; the combobox accepted the typed text but reset the heading back to "30 deals from Fort Lauderdale..." after Enter.

**Working two-step pattern via `browser_console` (React value-setter):**

```js
(() => {
  const inputs = document.querySelectorAll('input[role="combobox"]');
  // The origin combobox is the one currently showing the old value
  const target = inputs[1]; // second combobox in Flight Deals Beta header
  const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
  setter.call(target, 'JFK');
  target.dispatchEvent(new Event('input', { bubbles: true }));
  return target.value;
})()
```

Then either:
- wait ~1s for the React listbox to render and call `browser_click` on the matching `<option>` (e.g. `John F. Kennedy International Airport (JFK)`), OR
- send `ArrowDown` + `Enter` to accept the top suggestion.

Confirm the origin switch took by reading the page H2:

```js
document.querySelector('h2').innerText
// "30 deals from John F. Kennedy International Airport for a week-long trip in the next 6 months"
```

This is the same React-controlled-input pattern that bites on most Google search UIs (Google Travel, Flights, Maps, Hotels). Keep this snippet in the toolbox; it saves a full reload.

## Cron delivery pitfall (re-confirmed)

The scheduled prompt said "auto-delivered, do not call `send_message`" — older embedded task text mentioned `send_message`. Wrapper wins; the digest + verified artifact URL went into the final response. The 2026-06-02 reference file already encodes this, and it still applies.

## Verification + cleanup

- Static server: `python3 -m http.server 9188 --bind 127.0.0.1` (PID 16191, background).
- Tunnel: `ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -o ExitOnForwardFailure=yes -R 80:127.0.0.1:9188 nokey@localhost.run` (PID 16355, background). `cloudflared` is not installed on this Mac mini, so localhost.run is the default.
- Verification: `urllib.request.urlopen` with default SSL context, check `r.status == 200`, `title` in body, no `Tunnel website ahead` interstitial in first ~3 KB.
- Persisted: `~/.hermes/tmp-hosts/travel-radar-2026-06-09/{index.html, state.json}` with server PID, tunnel PID, host, ttl_hours=48.
- Auto-cleanup is delegated to the existing tmp-hosts cron contract; do not re-implement here.

## HTML artifact structure that worked

- Mobile-first light theme.
- Header + 3 grouped sections: Easy from home, Worth positioning, Flagged (risk-adjusted SKIP).
- One card per finding: route, dates, airline, stops, current pp, typical pp, savings, % off, grade pill, verdict, caveats block.
- `v-killer` (red) / `v-strong` (orange) / `v-fair` (yellow) / `v-warn` (light yellow) pills.
- `pill-home` (green) / `pill-pos` (purple) / `pill-warn` (red) on the route line for origin category.
- Geopolitical caveats wrapped in a red-tinted `.caveats.geopol` block (Gulf/Middle East routing).
- ULCC caveats wrapped in a yellow `.caveats` block with explicit "$+X family" math.
- Desktop comparison table via CSS `@media (min-width: 720px) { table { display: table; } .cards-only { display: none; } }`.
- Card/points note kept to one card at the end.
- "Top 3" list duplicated as a final summary so the phone-glance user gets the punchline without scrolling.
- Footer: method/sources, bag-adjusted math caveat, positioning cost caveat, legend.

## Suggested future runs

- Add a `Breeze` row to the ULCC caveat copy when a Breeze card dominates. Breeze is usually slightly less punitive than Allegiant (1 free carry-on small, 1 free checked on some fares), so the add-on math differs.
- Consider extracting via `els.textContent` instead of `innerText` for performance on slower connections — `innerText` triggers reflow.
- If a run has 3+ positioning cards from the same hub, group them in a sub-section ("From JFK") before showing other hubs.
