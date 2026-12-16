# Upload header-back centering + dropzone typography fix — 2026-05-02

Context: Max reported: `header-back is not centered no upload. typografy makue is the same on every page -> upload-page__dropzone ( Neue Regrade )`.

Fix applied:
- `src/components/Header/header.scss`
  - `.header-back` needed `justify-content: center` in addition to `align-items: center`.
  - Added `box-sizing: border-box` so the fixed 44x44 mobile/upload button remains geometrically centered when bordered/padded.
- `src/pages/UploadPage.scss`
  - `.upload-page__dropzone` explicitly sets `font-family: $neue, sans-serif` and `font-synthesis: none`.
  - `.upload-page__drop-copy` explicitly sets `font-family: $neue, sans-serif`.

Verification used:
- Runtime browser probe on `http://localhost:3201/upload`.
- Compare `.header-back` rect center to child `svg` rect center; both were `(126, 101)` in the verified desktop/upload run.
- Confirm computed font family for `.upload-page__drop-copy`: `"neue regrade", sans-serif`.
- `CI=true npm test -- --watchAll=false UploadPage.test.js Header.test.js` passed: 2 suites, 15 tests.
- `npm run build` compiled successfully with only existing Browserslist / `fs.F_OK` warnings.

Reusable lesson:
- For SoundVista UI parity corrections, do not trust inherited button text styles. Interactive elements may not inherit the same font consistently because browser/user-agent button styles can leak through. Explicitly set `$neue, sans-serif` on page-specific button/dropzone wrappers and visible text spans.
- For icon-only fixed header buttons, center both axes and verify with actual DOM rect centers, not visual guesswork.
