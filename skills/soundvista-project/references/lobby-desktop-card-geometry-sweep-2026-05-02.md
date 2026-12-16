# Lobby desktop card geometry sweep — 2026-05-02

Context: continued SoundVista Figma parity work on `/lobby` desktop after deterministic `LobbyFigmaLayer` was already in place.

Useful technique:
- Use the real parity export target as the metric source, not browser vibes.
- For quick CSS geometry sweeps, inject candidate styles with Playwright and compute `pixelmatch` against the generated `target.png` using repo-local `pngjs`/`pixelmatch`.
- Treat style-injection wins as directional only. Confirm candidates with the project parity script before keeping them.

Measured learning:
- Moving/shrinking the left/right foreground cards mattered more than broad haze/background tweaks.
- Desktop lobby improved from `29.5531%` diff to a verified `27.623%` diff by moving and shrinking DAN CURRY and SV PODCAST cards.
- Verified run: `test-results/parity/2026-05-02T05-26-35-840Z/lobby-default-desktop`.
- The verified best before tool cutoff used roughly:
  - DAN CURRY: `top: 210px; width: 225px;`
  - SV PODCAST: `top: 245px; width: 185px;`
- A later scratch candidate changed DAN to `top: 205px; width: 215px`, but tool limits stopped final real parity verification. Revert to the verified 210/225 if it regresses.

Pitfalls:
- Scratch Playwright runs sometimes produced anomalous `23.8194%` results that did not reproduce in the real parity script. Do not trust those without a real `npm run parity:capture ...` run.
- Darkening featured-card images looked promising in scratch but worsened the real parity run (`27.623%` → `27.64%`), so image filter was reverted to `saturate(0.6) brightness(0.56)`.
- Long grid sweeps can hit tool/timeout limits. Keep sweeps small, verify the best real candidate early, and avoid stacking unverified tweaks.

Next verification commands:

```bash
npm run parity:capture -- --route /lobby --state default --viewport desktop --base-url http://localhost:3201 --no-start
npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile --base-url http://localhost:3201 --no-start
npm run build
CI=true npm test -- --watchAll=false
```
