# Lobby desktop header/nav parity pass — 2026-05-02

Context: continuation of SoundVista design alignment on `/lobby` default desktop, with dev server on port 3200 and `REACT_APP_DEV_AUTH_BYPASS=1`.

Measured run sequence:

- Prior useful baseline: `test-results/parity/2026-05-02T01-57-15-923Z/lobby-default-desktop`, diff about `38.52%`.
- After header/wordmark/nav fixes: `2026-05-02T02-11-55-674Z`, diff `37.9246%`.
- After adding explicit desktop positions for ambient cards 6-12: `2026-05-02T02-16-51-272Z`, diff `37.9256%` — visually richer but metric-flat.
- Broad top-center green haze experiment: `2026-05-02T02-17-57-824Z`, diff `38.0479%` — reverted.

Useful changes from this pass:

- Lobby topbar should be close to Figma desktop geometry: `top: 75px`, `right: 104px`, `width: 216px`, `height: 52px`.
- Lobby header fixture identity should render `Alex R` and a deterministic local avatar instead of depending on dev-auth user identity.
- Lobby wordmark should use the standard `soundVistaWordmark` asset and fixed desktop position around `top: 75px`, `left: 104px`, `width: 100px`.
- Lobby navbar should force the consumer role even if dev auth user has creator access; otherwise the extra creator/upload item expands the dock and worsens desktop parity. In this pass DOM navbar width dropped from `524px` to `412px`.
- Existing ambient card DOM items 6-12 had no desktop SCSS positions. Add explicit desktop positions before declaring the scene complete, but expect small or flat metric movement unless the target card bounds are matched more exactly.

Regional diff before/after from old baseline to improved run:

- full: `38.52 -> 37.92`, delta `-0.59`
- header: `71.32 -> 69.03`, delta `-2.29`
- topbar: `70.35 -> 67.55`, delta `-2.80`
- bottom: `34.42 -> 33.83`, delta `-0.59`
- Ask Vista: `45.00 -> 44.52`, delta `-0.48`

Tools/technique:

- Use generated `target.png`, `current.png`, `diff.png` as truth. Browser vision is good for triage but can give generic/incorrect advice on structural card layout.
- Project-local `pngjs`/`pixelmatch` scripts are useful for regional before/after diffs; write them under repo `.hermes/` as scratch if needed.
- ImageMagick is installed, but `montage` may emit Ghostscript/Freetype warnings; plain `magick image1 image2 +append out.jpg` worked better for simple contact sheets.
- Python Pillow was not available in this environment; don't rely on it.

Pitfalls captured:

- A plausible broad background/green spotlight adjustment can make pixel parity worse even when it seems closer by eye. Run parity and revert immediately if total/region diff rises.
- Adding more visible background/ambient cards may improve perceived target structure but not the total diff. Do not stack more scene complexity without measuring.
- The remaining desktop diff after header/nav fixes appears dominated by exported Figma lighting/background/camera/artwork composition and exact card bounds. Next high-leverage pass should tune the three foreground card geometries using crops/regional diff, or extract exact Figma bounds if available, rather than continuing random haze tuning.
