# Approved-design restores (TantraStudio)

## The rule

When Max says a page is **"broken"** or **"changed"**, the fix is to **restore the version he approved from git history** — never to build on top of the current one. Building on top makes it worse: told the page was already broken, a session added a real video to the hero of the already-rejected design, and Max's reply was "what shipped now is broken."

Find the approved version before touching anything:

```bash
git log --oneline --follow -25 origin/main -- <page>
```

The commit just before the redesign is the approved state. Then diff, do not guess.

### Triage first: "gone" usually means a broken LINK, not a missing page

When Max says a page has **disappeared**, **vanished** or **gone**, do not begin restoring — establish what he is actually seeing. The page is usually live and the defect is a link TO it:

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://tantrastudio.app/sessions/<page>   # 200?
curl -s https://tantrastudio.app/sessions/<page> | grep -c '<h1'                     # real content, or a soft-404?
curl -s https://tantrastudio.app/sitemap.xml | grep -c <slug>                        # still advertised to crawlers?
```

Then extract `<header>...</header>` from the suspect page and from a page whose markup is current (the homepage is a good baseline), and compare the sets of `href`s in python. A page restored from an older commit carries an OLDER menu, so entries added since are silently missing — which reads as "the page is gone" while the page itself never moved. Report what you found rather than assuming deletion.

## Case: the online course landing page (2026-09-10)

`site/sessions/tantra-online-course.html`

- **Approved design** = the editorial `course-hero` layout: eyebrow, `h1`, `promise`, `lede`, proof bullets, one CTA. Last approved commit `7fdefaa` (09-09 16:28).
- 09-09 22:12 `ddfea5a` ("rich shibari-style course detail page") swapped the hero for a `video-card` whose play button was **INERT** — no `<video>`, no iframe, nothing behind it. It traded a working text-led sales hero for a play affordance that did nothing when clicked.
- 09-10 10:16 `282a0d5` added **57 video stills** to the lesson rows (+57 lines, exactly one per row).
- Max's verdict: *"this page changed and have some frames from video. why? previous version of magnet was good. so what shipped now is broken."*

### Restore recipe

```bash
git worktree add -q /tmp/ts-restore -b restore-magnet-course origin/main
git show 7fdefaa:site/sessions/tantra-online-course.html > site/sessions/tantra-online-course.html
```

Then re-apply ONLY the later fixes worth keeping:

- `3c35f1d` — analytics script before chat script (analytics-before-chat wiring).
- `a2e7eaa` — repoints 7 dead nav/footer routes the restored page inherited.

Verify before pushing (all five must pass): `site-tools/validate-site.py`, `check-links.py`, `check-analytics-wiring.py`, `check-card-pricing.py`, `check-jsonld.py`.

Expected live signature: `course-hero=13`, `<video>=0`, `course-posters=0`, h1 = "Learn the art of tantric massage — for men, women, and couples.", and 4 `data-buy-course` CTAs.

### What he objected to (and what is fine)

The **static photos** under `site/assets/session-imgs/course/` (`m1-couples`, `m2-couples-table`, `m2-faq-desk`, `m2-marketing`, `m3-lingam`, `m4-yoni`, `m6-nuru`) are part of the approved page — keep them. What he rejected is `<video>` at the hero and per-row video stills.

## A whole-file restore also reverts that page's header and footer

`site/**` has **no shared nav include** — `<header class="site-header">` and `<footer class="site-footer">` are copy-pasted into every HTML file. So `git show <old-commit>:<page> > <page>` restores the OLD menu along with the content, and any nav entry added between then and now silently disappears from that one page. This broke production: the restored course page lost the `/sessions/shibari-teachings` entry every sibling page had, and Max reported it as the shibari page having disappeared.

After every full-file restore:

1. Resync the header/footer from a page whose markup is current — do not hand-edit the old block.
2. Prove it: fetch the restored page and the homepage live, extract both `<header>` blocks, and diff the href sets in python. Any `-` line (present on the homepage, absent on your page) is a regression you introduced.
3. Take only the page's own content from the old commit; the shell around it comes from today.

Diff the footer the same way. Footers legitimately vary a little by page, so REPORT differences you choose not to restore rather than deleting working links.

## His vocabulary: "magnet"

"The magnet" = the restrained lead-magnet/editorial hero style — `.magnet-hero`, used on `site/sessions/shibari-guide.html` (the file comments itself as the "Lead-magnet funnel"). When he benchmarks a page against "the magnet", he means **that text-led layout, not a media-heavy one**. It is the opposite of a video-card hero.

## Dead assets that keep reappearing on this page

- `og:image` and `twitter:image` pointed at `https://tantrastudio.app/assets/session-imgs/tantra-online-course.jpg`, which **404s** — every share of the page rendered with no preview image. Repointed to `couples-tantra.jpg` (2183x1455). Vision-verify any replacement is clothed and public-safe first: this image is exactly what WhatsApp/Slack/X show in a link card.
- `<script src="/assets/lead-form.js">` **404s** while the page contains no `<form>` at all — the tag is orphaned. Removed; delete it again if a restore brings it back.

Note `site-tools/check-links.py` does **not** check `og:image`/asset URLs or `<script src>`, so these pass CI while being broken. Check them explicitly with curl.
