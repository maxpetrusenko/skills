# Space/Science Video Claim Verification Bank (Kurzgesagt-class)

Reusable source stack + computation recipes for verifying claims in popular
space/astronomy explainer videos (built 2026-08-16 on "Why Humanity Will Never
Leave The Solar System", Cyl3X88KEgg). Kurzgesagt's numbers are unusually well
grounded — typically everything checks within 10-30% — but two claim classes
need softening in the draft.

## Source stack (all curl-able, no auth)

| Claim | Source | URL |
|---|---|---|
| Spacecraft speeds (Parker Solar Probe 430,000 mph / ~700,000 kph) | NASA Science mission page | https://science.nasa.gov/mission/parker-solar-probe/ |
| Oort Cloud extent (2,000-200,000 AU = 0.03-3.2 ly) | NASA + Wikipedia | https://science.nasa.gov/solar-system/oort-cloud/ + https://en.wikipedia.org/wiki/Oort_cloud |
| Nearest star census (parallax, spectral types) | RECONS TOP100 | http://www.recons.org/TOP100.posted.htm |
| α Centauri distance (4.3441 ly, G2V) | Wikipedia nearest stars | https://en.wikipedia.org/wiki/List_of_nearest_stars_and_brown_dwarfs |
| Interstellar propulsion physics (rocket equation, fusion/antimatter) | Wikipedia | https://en.wikipedia.org/wiki/Interstellar_travel |
| Relativistic light-sail concepts (15-20% c, 20-30 yr, ~4 yr message) | Wikipedia Breakthrough Starshot | https://en.wikipedia.org/wiki/Breakthrough_Starshot |
| Habitable-zone fallacies (Mars in HZ and uninhabitable) | Wikipedia | https://en.wikipedia.org/wiki/Circumstellar_habitable_zone |
| "Flying Machines Which Do Not Fly" NYT editorial (Oct 9 1903, 1-10M years; flight 69 days later) | Wikipedia article (verify via API: action=query&prop=extracts) | https://en.wikipedia.org/wiki/Flying_machines_editorial |

## Computation recipes (do these yourself; don't trust the video's derived claims)

- 0.2c = 59,958 km/s = 215.8M km/h (video says 60,000 / 216M — exact).
- Travel time at fraction f of c: distance_ly / f years.
- Kinetic energy at 0.2c (non-relativistic is fine, gamma=1.02):
  E = 0.5 * m * v^2; 1 kt TNT = 4.184e12 J.
- Iron atom (56 amu) at 0.2c ≈ 1.0 GeV — matches "damage track ~0.1mm deep".
- Golf ball (45g) at 0.2c = 81 TJ ≈ 19.3 kt vs Hiroshima ≈ 15 kt → 1.3x.
  The video said "more than double" — an OVERSTATEMENT; draft as "Hiroshima-class".
- Oort at 176 km/s (635,000 km/h): 100,000 AU ≈ 2,700 yr (video rounds to
  2,500 — direction verified, keep video's number with "about").
- Star count within radius R: RECONS parallax values >= 1/R_pc arcsec. For
  R=12.5 ly (0.2608"), regex-count parallax decimals in the RECONS page:
  35 star entries (video said 34 + 6 brown dwarfs — "about three dozen" is the
  honest phrasing).
- "0.02% of the Milky Way": only true as a LINEAR fraction (25 ly / ~105,000
  ly diameter = 0.024%). Volume fraction is ~1e-9. Phrase as "width" or
  "span", never volume.

## Calibration lessons for the draft

- Rounding is normal: 20 yr vs 21.8 computed, 2,500 vs 2,700, 10,000 yr slow
  ship vs 7,400 computed. Keep the video's round numbers with an "about",
  don't "correct" them.
- Soften only where the video overclaims (golf ball 2x -> 1.3x) or where a
  figure is only true under a specific interpretation (0.02% linear).
- Verify famous history anecdotes against Wikipedia's dedicated article
  (the 1903 editorial has its own page; the "one to ten million years" quote
  and 69-day gap are exact).
