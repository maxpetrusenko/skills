# Cinematic scrollytelling homepage sketches

Session pattern: maxpetrusenko.com cinematic redesign exploration, before production implementation.

Reusable workflow:

1. Treat AI video tools (Veo/Flow) as asset generators, not the website engine.
2. Build disposable standalone HTML sketches first, then replace placeholders with generated `.mp4`/`.webm` loops after the direction is chosen.
3. If repo access exists but production change scope is not explicit, create sketches under a dated `sketches/<date>-<topic>/` directory and do not touch app code.
4. Include a comparison board (`index.html`) plus 2-3 variant directories, each with `index.html` and `README.md`.
5. For cinematic scroll sites, vary the design stance, not just colors:
   - integrated conceptual narrative
   - commercial conversion-first narrative
   - editorial/premium personal-brand narrative
6. In each sketch, mark video placeholders explicitly and include an asset plan: loop count, duration, subject, and fallback requirements.
7. Recommend a first-build direction and a hybridization path instead of leaving the user with a pile of options.

Verification notes:

- Open the comparison board and each variant with browser tools.
- Check console errors for each page.
- If browser vision fails because the model is overloaded (e.g. Gemini 503), do not block the task. Use browser snapshot + console + file sanity checks, and be explicit about the limited visual QA.
- Fix obvious local path mistakes in standalone sketches, especially relative image paths from nested variant directories.

When the user asks for a concrete phone-reviewable preview rather than multiple options:

- Build one focused standalone HTML prototype and deploy it to a public URL. Do not stop at `file://` or localhost when they want to check it on iPhone.
- Preserve the current live site's real navigation labels and hrefs unless explicitly redesigning information architecture.
- Use source material as the story spine: e.g. persona/brain/notion research becomes `signal → voices → clusters → synthesis → operator`, while AI video stays an atmospheric layer.
- Use sticky full-viewport staging, scroll-step cards, and video state switching by IntersectionObserver. Keep readable dark overlays on top of motion.
- For generated video assets, verify actual browser load state, not just file existence: `readyState`, `videoWidth`, `videoHeight`, `duration`, `paused`, and `error` from `document.querySelectorAll('video')`.
- Verify public asset serving with HEAD requests for HTML and each MP4/WebM. A page can look fine locally while remote video MIME or upload failed.
- If Netlify CLI `sites:create` prompts or crashes after slug collision, use `netlify api createSiteInTeam --data '{"account_slug":"...","body":{"name":"..."}}' --debug`, parse the returned `site_id`, then `netlify deploy --site <site_id> --dir <dir> --prod --no-build --json`.
- Save the source somewhere durable, not only `/tmp`, and include a one-command `deploy.sh` for the next iteration.

Useful implementation guidance once production starts:

- GSAP ScrollTrigger for pinned/scrubbed sequences.
- Short loopable videos as chapter backgrounds.
- One signature canvas/WebGL layer max; avoid WebGL everywhere.
- Reduced-motion fallbacks and lighter mobile assets.
