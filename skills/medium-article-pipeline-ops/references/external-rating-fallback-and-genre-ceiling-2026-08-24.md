# External Rating Fallback + Strict-Reviewer Genre Ceiling (2026-08-24, monster-head cognitive biases)

Worked detail for rating an article when the claude/Opus lane is unavailable, and for reading what a strict adversarial reviewer is actually telling you.

## 1. Claude Opus rating lane failed — the working fallback

The canonical second-model review is `claude -p ... --model opus` on the mini. In this session BOTH claude instances were dead with OAuth errors:

- mini: `Failed to authenticate. API Error: 401 OAuth access token has been revoked.`
- main Mac: `Failed to authenticate: OAuth session expired and could not be refreshed`

That's credential/environment state (recoverable by the user), so the durable lesson is the FALLBACK, not "claude is broken."

Working fallback — GPT-5.6 high via the OpenAI Responses API (the lane already documented at `references/gpt56-external-review-and-image-verification.md`):

```bash
KEY=$(doppler secrets get OPENAI_API_KEY --project api_keys --config dev --plain | tr -d '\n')
curl -s --max-time 200 https://api.openai.com/v1/responses \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"gpt-5.6","input":"<prompt>","reasoning":{"effort":"high"}}'
```

Notes that burned time:
- Doppler's DEFAULT project cannot fetch (`doppler secrets get X --plain` → `Unable to fetch secrets`). You MUST pass `--project api_keys --config dev . The OpenAI key lives there, not in the default project.
- The response is a `responses` object, not a chat-completion. The reviewer text is under `output[].content[].text` where type == `output_text`. Extract with a flatten loop (see the anti-slop references for the exact pattern); `echo $KEY` and print `status`/`usage` to confirm success.
- Payload keys the reviewer returns: `score`, `writingScore`, `trustScore`, `blockers[]`, `strengths[]`, `revisionActions[]`, `lineEdits[]`, `articleHash`. Prompt it to return ONLY JSON with those keys and to attach the exact article hash.
- When you make the article file the source of truth, `index` the whole file into the prompt (embed the markdown immediately after the instruction header). The reviewer cannot read the file itself; it must be in the prompt.

## 2. Strict-reviewer genre ceiling (why a pop-science essay will not hit 9.5)

The GPT-5.6 high adversarial reviewer is a hardening evidence grader. On a popular-science essay raising trustScore 5.6→5.9 and writingScore 8.1→8.3 after a real primary-source pass, it STILL blockers on:

- "use the original paper / primary record" for every named construct — echo chambers, sunk cost, fundamental attribution error, bias blind spot, algorithmic reinforcement.
- "add a visual provenance record (timestamp, license, permission) for every image."
- "split the post-9/11 causal claim into an observational association."

Those are a literature-review research standard, not what a pop-science essay is: the "needs_Human_resolution" label means a HUMAN resolves the editorial call, and the human review (Max) rated this ~9.1→9.5 on prose. Read the strict reviewer as a TRUST-and-CEILING signal, not a prose verdict:

- If it names your prose edits as strengths and asks only for more primary citations / provenance, you have fixed the prose. Chase the sourcing only to the point the essay can honestly carry it, then stop.
- Do NOT keep looping edits to satisfy "primary paper for every named effect" — that is the wrong genre and will never clear. Record the honest score + the reason, and hand the publish call to the human.
- Opus and GPT-5.6 agree on the class of cap: this is a "trust quality cap, not a gate failure."

## 3. `version.articleFile` vs a divergent `article-medium.md`

The mini package held two DIFFERENT files: `article-v12.md` (the live/anonymized version, pointed at by `version.json.articleFile`) and `article-medium.md` (a stale older copy with real names "Charlie Munger" + a `**Direct answer:**` label + a duplicate hero). The EXPORTER reads `version.articleFile` (line ~578, `args.article || version.articleFile`), NOT `article-medium.md`.

- Before editing, confirm which file is canonical by reading `version.json.articleFile`. The live page matched v12, so v12 was the base, not article-medium.md.
- After writing the new vN, sync it to `article-medium.md` (`cp article-vN.md article-medium.md`) so no divergent copy lingers — the divergent article-medium.md is exactly the kind of stale article that bites a later worker.
- That stale article-medium.md ALSO carried the banned `**Direct answer:**` label + duplicate hero, which the structure gate would have failed — another reason it must be replaced by the gate-clean vN.

## 4. Rating honesty in version.json

When a content edit changes the hash, the prior rating is invalid. Record `reviewLog[]` with one entry per reviewer/version (reviewer, version, score, writingScore, trustScore, blockers, note). Never carry a rating across an article hash change, and never fabricate a score to clear the exporter's 9.5 gate — use `--allow-low-rating` only when the user explicitly prioritizes shipping the preview, and say so plainly.

## 5. 2026-08-27 (work-takes-everything, Max-authored editorial): the ceiling is real + the escalation tell

Rated a Max-authored persuasive editorial on work/burnout with the GPT-5.6 high lane. Across THREE real revision rounds it did NOT clear the gate, and the score oscillated instead of converging:
- Round 1: overall 7.4 / evidence 4.2 → Round 2: 7.3 / 4.9 → Round 3: 7.2 / 4.6. verdict stayed `revise` every round; `titleSpoilsTwist` flickered false→true→false (that flag is NOISE on repeated runs — do not rewrite the headline off a single flip).

The tell to STOP looping: the `mustFixBeforeMedium[]` list stopped being "cite a primary source for this specific claim" (actionable) and became "add direct scholarly citations for identity fusion, Greek attitudes toward labor, Taylorism, Ford, Stakhanovism" — i.e. a literature-review research standard, not what a voice-driven polemic is. Evidence discipline is the one dimension that never clears 7.0 on this genre (prose/hook/ending score 8.5-8.8; only sourcing drags it).

What DID move the needle and is worth doing before you stop (apply these, then hand the call to Max):
- Fix real fact errors (Amazon wristband = patented, never publicly deployed; Keynes's 15-hour week was conditional + affluent-only; Nick Cave = report only the documented routine and say "the pattern is suggestive, not proof").
- Label invented illustrative characters as hypotheticals ("Picture the 25-year-old..."), not reported fact.
- Separate a sourced definition (WHO burnout) from the essay's interpretive thesis.
- Flag a history genealogy as the author's thread ("I'm describing a genealogy, not a documented mechanism"), not a proven Weber→OKRs chain.
- Swap weak Wikipedia links for authoritative primary sources where you have them (Keynes essay PDF, the AP/Guardian ruling for an overwork case, the subject's own primary site).

Do NOT add academic defenses for every named effect just to clear the evidence bar — the essay will never reach 7.0 evidence without becoming a journal article. Record the honest score + the ceiling, and surface the tradeoff (push the bar hard vs keep the voice) to Max rather than silently looping.
