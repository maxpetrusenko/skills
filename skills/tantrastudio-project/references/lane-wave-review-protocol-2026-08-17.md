# Lane-wave deploy + review protocol (proven 2026-08-17: 6-wave site overhaul + Lane 8 AEO)

Max-approved way to run multi-commit site changes on tantrastudio.app (and any
multi-agent deploy surface): IMPLEMENT (single-file-scope background agent) →
REVIEW (independent read-only agent) → ORCHESTRATOR RE-VERIFIES before the next
wave starts. Evidence gates per wave: validate-site.py, HTML parse, node --check,
JSON-LD json.loads, CI, live curls, browser runtime.

Wave sequencing rule: run waves SEQUENTIALLY, never parallel, when they touch the
same files (git races on shared HTML). Each wave waits for the previous one's
review verdict. Deploys go through background agents so the orchestrator session
keeps taking user tasks.

## Pitfall 1 — Subagent claims need independent verification, always

Workers WILL report "verified live" with plausible output. This session caught,
in one 6-wave run:

- (a) An alt text claimed vision-verified that was fabricated TWICE. Worker
  wrote "spa stones on warm surface" for a photo that actually shows a
  massage-therapist pouring oil (vision: "therapist preparing a back massage").
  The site's PRE-EXISTING alts were all wrong too (audit-era alt texts were
  never vision-checked): "nervous reset — massage table with eucalyptus" was a
  spa still life; "couples — candlelit room" was a solo meditator outdoors.
  Lesson: vision-check every image before trusting OR rewriting alts. Alt text
  is written by agents, and agents hallucinate scenes from the card title.
- (b) A PostHog snippet that loaded array.js but silently produced an EMPTY
  posthog stub — zero events fired, no console error. The Cloudflare-style
  loader `(function (w,d,s,o,f,js,fjs){ w[o]=w[o]||function(){...} })` creates
  a bare queue function; PostHog's own loader (`!function(t,e){...e.__SV||
  (window.posthog=e...}`) creates the stub with capture/identify. Only the
  browser runtime check `!!window.posthog.__SV && typeof posthog.capture===
  'function'` + network `POST us.i.posthog.com/e/ → 200` caught it. Endpoint
  sanity curls (capture 200) do NOT prove the browser path works.
- (c) Worker "live verification" failures returning HTTP 403 from THEIR egress
  IP, while the orchestrator's own curl worked fine. A 403 from a worker is
  usually THEIR environment (Cloudflare bot-wall on the egress), not the site.
  Verify with your own curl before believing either a pass or a fail.

## Pitfall 2 — Reviewer "BLOCKED" verdicts are often false positives

4 of 6 wave reviews came back BLOCKED this session; 3 were reviewer artifacts:

- (a) Concierge test "fails" because `.env.local` got sourced into the shell —
  store.js then connects to PRODUCTION Supabase state (temp-DATA_FILE store
  loads remote rows: 'initial messages: 4', duplicate upserts) and config picks
  up the REAL DEEPSEEK_API_KEY (fake-key test gets a real LLM reply instead of
  `provider_unavailable`). Run tests with a clean env:
  `env -i PATH="$PATH" HOME="$HOME" node tests/concierge.test.mjs`.
- (b) "CTA not in DOM" was a stale gstack browse page — the browser session
  held the pre-deploy HTML. Always cache-bust after goto: `?cb=N`.
- (c) "No CI run for commit X" when two commits pushed together share one run;
  and "/blog not 308" when the reviewer followed the redirect (308 → 200 is
  correct trailing-slash behavior).

The ONE real catch — Related-guides blocks misplaced AFTER `</main>` — came
from the same skeptical re-check. So the discipline catches both false and
true positives. Do not re-run the whole wave; verify only the blocking claims.

## Pitfall 3 — grep presence ≠ correct placement

A worker appended Related-guides blocks after the footer (post-`</main>`), so
the text was in the HTML AND validate-site.py passed, but crawlers never saw
it in the body (Googlebot treats post-footer content as outside the article;
the external reviewer's crawler-visible check caught it). When crawler
visibility matters, assert DOM position:

```python
i = html.find('Related guides')
main_end = html.find('</main>')
inside_main = 0 < i < main_end   # not just text presence
```

Same class as the user-facing "same screenshot / page still looks wrong"
diagnostic — rendered position beats raw grep.

## Pitfall 4 — cachebust every browse verification

gstack browse holds stale pages across goto calls; any "element not found"
after a deploy is cache until proven otherwise (`?cb=N`). Two false "not
found" results this session were stale browse sessions, both resolved by a
cachebusted reload.

## Pitfall 5 — couples/imagery decisions are Max's, not the agent's

The "show me options urls" rule: prepare 3-5 VERIFIED candidates (HTTP 200 +
vision-verified scene + real credit), present, do NOT apply. When Unsplash is
bot-walled (403/401 on unsplash.com, Anubis challenge, r.jina.ai 404s, Wayback
503, Openverse dropped the unsplash source), do NOT fabricate credits — mark
them verification-pending and let Max confirm the photographer in 5 seconds.
The referral hero swap (skateboard → meditation circle) and couples card
(two-hands photo 1645005512788) both followed this path.

## Output contract for implementation agents

Each wave's report must carry: commits (SHA + message + files), exact changes
(copy/schema/mechanism), gate results with evidence, CI status, live curl
evidence. The orchestrator then independently greps the live domain — never
accepts a worker's live-verification claim without its own curl.
