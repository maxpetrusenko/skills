# Medium preview export and live deploy

These notes cover two separate artifacts: the generated preview and the public site
deployment. The shared V6 framework, V6 formatter, and semantic prose review control
article readiness.

## Preview

`social-poster/scripts/export-medium-public-preview.mjs` writes the package into the
site's `public/medium/<slug>/` directory. Run it from the repository that owns the
current exporter and pass the exact package and article file. Verify the current
Markdown hash, title, article-specific body marker, link set, and referenced image
paths in the generated HTML. Re-export after any text or asset change.

If a legacy exporter demands review metadata that the V6 package intentionally does
not produce, use its review-only compatibility option only after the V6 formatter
and semantic review have passed. Do not fabricate rating, title-candidate, or
prepublish artifacts, and do not treat a bypass as a quality judgment.

## Live deployment

The public site can be built and deployed separately from preview generation. Follow
the site's current Cloudflare Pages workflow or deploy script. A git push alone may
leave the public build unchanged.

After deployment, fetch the final URL and verify HTTP 200, final title, an
article-unique marker, source hash where exposed, expected links, and every image.
Check the deployed commit or workflow head SHA. A successful workflow or a 200 shell
without current body markers is not live-content proof.

Keep local preview, public review copy, Medium draft, scheduled story, and published
article as separate states. Do not claim one from evidence of another.
