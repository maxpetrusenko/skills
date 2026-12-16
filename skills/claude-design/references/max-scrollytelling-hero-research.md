# Max Petrusenko scrollytelling hero research pattern

Use when designing or prompting a scrollytelling/personal-brand hero page for Max Petrusenko or a similar multi-lane founder/operator identity.

## Proven context sources

1. Live site first, not vibes:
   - `https://www.maxpetrusenko.com/`
   - `/tech`, `/about`, `/proof`, `/identity`, `/blog`, `/who-is-max-petrusenko`, `/links`, `/spirituality`
   - Current homepage posture: clear but service-directory-like. Existing copy anchor: `Systems for scale. Presence for depth.`
   - Existing site lanes: AI automation, Claude Code/n8n/workflows, proof/case studies, somatic/Mindfold/Presence Atelier.

2. Brain and Notion:
   - GBrain queries that surfaced useful context: `scrollytelling`, `maxpetrusenko.com`, `Max the Meta-Technologist`.
   - Useful GBrain slug observed: `raw/notion-live/scrollytelling-34b272b5-c0a4baba`.
   - Notion pages observed: `ScrollyTelling`, `Scrollytelling page`, `Projects`.
   - Notion scrollytelling notes included: Figma web design trends, Prezi reference, skeleton rebuild preview, desire to use Max/photo/visual references, and wellness/bodywork video prompts.

3. Persona seed from user's pasted app:
   - 80 articles, 7 content voices, 3 clusters, 3 personas.
   - Strongest homepage option: `Max the Meta-Technologist`.
   - Persona vocabulary: fractal, primitives, execution state, superintelligent AI, zero-click, soft nuke, bottleneck, tribal knowledge, answer engine optimization, XZ utils backdoor, paradigm shift, AI autonomy, epistemic.

## Recommended narrative frame

Avoid making the page another equal two-card split between tech and somatics. The current site already does that. For a breathtaking scrollytelling hero, make the story about identity synthesis:

`80 articles -> 7 content voices -> 3 clusters -> Max the Meta-Technologist`

Core idea:

> Max studies systems until they reveal hidden state, then builds tools and spaces that make people less fragmented.

Strong hero line:

> Meta-technologist for systems, agents, and attention.

Strong subhero:

> I decode how intelligence breaks, scales, and reassembles, then build tools and spaces that make hidden state visible.

## Scroll arc

1. Noise
   - Social follows, 80 articles, scattered notes, terminal traces, article fragments, overloaded dashboards.
2. Pattern
   - Clusters form around AI, engineering, books, culture, somatics, crypto, science.
3. Compression
   - Seven content voices compress into three persona clusters.
4. Reveal
   - `Max the Meta-Technologist`, grounded in AI systems architecture, engineering, and books.
5. Bridge
   - Tech and somatics become one deeper theme: hidden state determines behavior.
6. Offer
   - Bring Max your stack, bottleneck, or signal problem.

## Visual direction

Best blend found:
- Linear: precise panels, thin luminous borders, engineering discipline.
- Runway: cinematic full-bleed motion and atmosphere.
- Apple/editorial: light-mode product restraint, spacious rhythm, one clear interactive accent.
- Vercel/Stripe only as secondary reference for typographic polish and product clarity.

Important repo-local constraint discovered in `/Users/maxpetrusenko/Desktop/AGENTS.md`: no dark mode for websites unless explicitly requested. For the Max site, avoid defaulting to black Linear/xAI aesthetics even if the persona is technical; use light cinematic editorial instead: ivory/paper background, graphite ink, restrained violet/indigo accent, warm amber secondary tones.

Avoid:
- Generic SaaS cards.
- Equal-lane service directory structure as the lead.
- New-age/bodywork visual clichés.
- Cyberpunk noise and fake dashboards.
- Sensual/erotic framing for somatic content.
- Dark-mode-first prototypes for Max's website unless Max explicitly overrides the local no-dark-mode guidance.

Use:
- Graph clustering.
- Persona cards.
- Article fragments as artifacts, not blog cards.
- Terminal traces and code snippets as texture.
- One restrained violet/indigo accent.
- Calm human/space imagery only after the identity system resolves.
- Scroll-scrubbed sticky visual stage as the prototype bridge toward real video.

## Pasteable short build prompt

Build a scrollytelling hero redesign for maxpetrusenko.com around `Max the Meta-Technologist`. Use the current site content, but reframe the homepage as an identity synthesis journey: 80 articles -> 7 content voices -> 3 clusters -> 1 primary persona. Start in information overload, animate article fragments and graph nodes into clusters, then reveal Max as a meta-technologist for systems, agents, and attention. Visual style: light cinematic editorial with precise Linear-style panels and Runway-like motion pacing; ivory paper background, graphite ink, thin luminous graph lines, restrained violet accent, large tight typography, no dark mode, no generic SaaS cards. Include sections for Parse, Segment, Synthesize, Reveal, Proof, and CTA. Preserve practical offers: AI automation, Claude Code/n8n workflows, somatic/Mindfold work, proof/case studies. Copy tone: sharp, calm, technical, embodied, no hype. Final hero line: `I decode how intelligence breaks, scales, and reassembles, then build tools and spaces that make hidden state visible.`

## Prototype pattern from May 2026 session

When asked to redo research/prototype, use this concrete delivery pattern:
1. Check live site with browser tools and inspect current homepage copy.
2. Query GBrain with `scrollytelling`, `maxpetrusenko.com`, and `Max the Meta-Technologist`; use `gbrain get <slug>` rather than `get_page`.
3. Check Notion pages `Website maxpetrusenko.com` and `ScrollyTelling` for current notes and any Google Flow video links.
4. Use web fallback if Firecrawl credits fail: DuckDuckGo HTML via Python/urllib and direct GitHub raw README fetches for gstack/gbrain context.
5. Create a local artifact, e.g. `docs/prototypes/max-meta-technologist-scrolly.html`, with a scroll-scrubbed sticky “film” stage. If real video is unavailable, prototype the video behavior with JS-driven graph/persona animation and leave a clear note that Google Flow clips should replace the stage later.
6. Create/update `docs/plans/max-meta-technologist-hero-prompts.md` with source summary, strategic read, prompt options, and implementation note.
7. Verify by serving the repo locally with `python3 -m http.server <port>`, opening the prototype in browser, and running a basic file/content check.

## Tooling note

If Firecrawl-backed `web_search` or `web_extract` fails with insufficient credits, use direct search/fetch fallbacks before giving up:
- DuckDuckGo HTML via `https://html.duckduckgo.com/html/?q=...`
- Python `urllib.request` with a browser User-Agent to read titles, descriptions, and headings.
- gstack browse for live-site text/data/console and browser vision for visual posture.
