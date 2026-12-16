# Adversarial / title / image tensions for source-video synthesis pieces (2026-09-04 body-transplant)

Hard-won on youtube-body-transplant-toples-lfvctmt5ydy. Use when an article is a synthesis of a source video with no original reporting and keeps bouncing off the strict editorial gates.

## Title: title-simplicity wants concrete; adversarial wants non-spoiler — they CONFLICT

- **title-simplicity** (3-model click judges, needs 2/3 >=7.5 on BOTH title+subtitle) rewards a title that names the concrete/twist-y thing.
- **adversarial (gpt-5.6)** flags `titleSpoilsTwist: true` and penalizes a title that reveals the mechanism/outcome. A title that names the twist ("The Body Transplant That Would Hand Your Memories to Someone Else") scored Title 5.0 + spoils=True.
- **The both-passes shape (proven on AI-scammers):** concrete OBJECT + visceral PERSONAL threat that does NOT state the resolution. "The Call That Knows Your Mother's Name" (concrete object + threat, withholds the ask-a-strange-question defense) got gpt 8.0/8.0 + gemini 8.0/9.0 + spoils=False.
- For a **philosophy/synthesis** topic the "twist" IS the thesis, so there is often NO title that clears both gates. The clean question form ("What Would You Feel If Your Body Was Replaced?") clears title-simplicity (title 8.0/8.0) + spoils=False, but GPT kept its Subtitle low. Expect a hard, possibly unresolvable tension; iterate a few real forms then stop (see the noise rule), don't loop forever.

## Subtitle: click-subtitle vs uncertainty-preserving — opposite directions

- title-simplicity wants a punchy, assertive, concrete subtitle ("The brain would keep your life's memories. The new body would make them feel like they happened to a stranger." -> gemini 9.0).
- GPT-5.6's adversarial wants the OPPOSITE: an uncertainty-preserving subtitle that does NOT assert memory survival or a stranger-feeling as fact ("No one has ever done it. The answer depends on which layer of 'you' you mean." -> adversarial Subtitle 6.5, but title-simplicity 0/3).
- No subtitle satisfies both on a synthesis piece. Pick the one that clears the gate you CAN win (title-simplicity is a hard exit-1 blocker) and accept the adversarial Subtitle may stay below its 6.0 floor.

## OriginalReporting (new blocking dimension, >=6.0, Max 2026-09-04 "more original reporting rather than essay")

Means: don't let a source video's OWN reporting get diluted into generic essay argument during editing. GPT bottomed this article at **1.5/10** and listed the must-fix pattern for a dilute article:
- Rebuild the immunology from **specialist** sources (vascularized composite allotransplantation, graft-versus-host disease, marrow chimerism) — not a general organ-transplant page.
- CORRECT loose figures ("roughly fifteen square metres of skin" -> a sourced adult body-surface range).
- DEFINE which procedure (head-onto-donor-body vs body-under-recipient-head) and keep ALL anatomy/immune terminology consistent; mixing them is an instant flag.
- MARKET every memory/identity prediction ("The transplanted brain would remember…", "every detail below is plausible") as an explicit hypothesis, not prediction.
- Add claim-level sources for the ~8 touched topics (spinal repair, interoception, skin immunogenicity, deafferentation, vestibular disruption, endocrine effects, body-ownership illusions, hand/face transplant) OR CUT the undeveloped references.
- State that face/hand transplant is a LIMITED analogy, not evidence for whole-body experience; reframe Demikhov "ownership" as a philosophical projection.
- Fact-check every surgical number / historical detail / quote / citation destination. This is the INVEST path (real sourcing), not a line-edit pass.

## Image content-match is PARAGRAPH-DEPENDENT (image-quality gate)

The LLM content-match (>=6.0) jumped **5.0 -> 8.0** just by MOVING a real-frame body image from the neurology paragraph to the surgical-plan paragraph and rewording its alt to describe that paragraph's claim. Place each real-frame image NEXT TO the paragraph it actually illustrates, and link the caption wording to that paragraph, not the piece's general theme.

## Source frame quality: Russian documentary sources are mostly unusable

The body-transplant source is a Russian-language documentary. The frame funnel (download 1080p `-f 137`, extract every ~5s, `facecount.swift`) gave 498 frames / 183 face-free, but essentially ALL of them carried Cyrillic text, a channel/watermark ("7 News Spotlight", "Chernobyl 3828 / TeleconStudio"), or heavy archival grain/blur. The single genuinely clean face-free high-res frame was a CGI operating-room mannequin. Expect this; a generated face-free overlay hero is usually BETTER than any real frame from such a source, and real frames are better used as a body image where the content-match holds.

## Deploy recap (worktree path, worked twice this session)

On a dirty feature-branch checkout: `git worktree add <wt> main`, rsync the exported slug dir in (`rsync -a --delete <src>/ <wt>/nextjs/public/medium/<slug>/`), `git add` ONLY the slug, commit, `git push origin HEAD:main` (rebase `origin/main` first — remote advances; take `git checkout --ours` on any add/add conflict is the WRONG side during a rebase — `--ours` is the BASE, so re-rsync the new export instead), then `gh workflow run cloudflare-pages-fallback-deploy.yml --ref main`, watch, verify live 200 + hero asset 200 + old hero 404.
