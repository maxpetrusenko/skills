# Engine-B weekly package contract

How the weekly canonical runner (`weekly_canonical_article.py`, manager repo) judges a
package, and the fastest path to a package that passes it. The editorial rules live in
`FRAMEWORK.md`; this file is mechanics only.

## The five files that decide publishability

| File | What the runner checks |
| --- | --- |
| `topic.yaml` | valid YAML mapping; non-empty `slug`, `venue`, `source_type`, `angle` (also write `collected`, `language`, `target_reader`, `live_question`, `must_include_facts`, `must_not_include`, `style_notes`) |
| `sources/manifest.json` | non-empty JSON list of `{url, file, sha256}`; `file` exists inside the package; `sha256` is the hex digest of those bytes |
| `hero-image.json` | Wikimedia evidence: title, author, image_url on `upload.wikimedia.org`, source_url, license, license_url; the article must embed `![title](image_url)` plus the exact credit line |
| `article-vN.md` | the highest N is the article of record |
| `rating-vN.yaml` | highest N; `outcome: pass|revise`, `article_sha256` equal to that article, `gates` mapping with factual/editorial/semantic, `rater_model` |

## Verify before reporting, with the runner's own code

```bash
python - <<'PY'
import pathlib, sys, hashlib
M = pathlib.Path('<manager-root>')            # .../manager/manager
sys.path.insert(0, str(M / 'scripts'))
import weekly_canonical_article as wca
from weekly_article_review import gate_states
import publish_generated_article as pga
pkg = pathlib.Path('<package>')
print(wca.topic_contract_problem(pkg))
print(wca.sources_manifest_problem(pkg))
print(wca.hero_contract_problem(pkg, M))
art, rat = pga.latest(pkg, 'article'), pga.latest(pkg, 'rating')
sha = hashlib.sha256(art.read_bytes()).hexdigest()
print(art.name, rat.name, gate_states(rat.read_text(), sha))   # want {'factual':'PASS','semantic':'PASS'}
PY
```

Empty strings are passes. Anything else is the blocker to fix before claiming the package.

## Source capture that the controller accepts

Allowed inspection tool labels: `hermes.web.open`, `browse.get`, `scrapling.extract.get`,
`package.sources`. Saved-file captures arrive as `package.sources` automatically once the
file's URL is in `sources/manifest.json`, which is why the manifest is the source list of
record.

Fetch the cleanest representation, not the rendered shell:

- AWS docs serve Markdown at the same path with `.md` appended
  (`.../SQSDeveloperGuide/standard-queues-at-least-once-delivery.md`). The HTML page is a
  shell with a "View a markdown version" link; the `.md` carries the full body.
- Stripe docs serve Markdown too (`https://docs.stripe.com/webhooks.md`,
  `https://docs.stripe.com/api/idempotent_requests.md`). The HTML is a 1 MB app shell.
- PostgreSQL, n8n and similar: fetch HTML, strip `script/style`, break on block tags, keep
  reading order.

Then hash what you saved:

```python
import hashlib, json, pathlib
pkg = pathlib.Path(package)
entries = [{"url": url, "file": f"sources/{name}",
            "sha256": hashlib.sha256((pkg/"sources"/name).read_bytes()).hexdigest()}
           for name, url in sorted(url_for.items())]
(pkg/"sources"/"manifest.json").write_text(json.dumps(entries, indent=2) + "\n")
```

Delete captures you end up not citing. A manifest entry the article never references is
harmless to the runner but invites "which page said that?" during review.

## Hero

```bash
python -c "import json,sys; sys.path.insert(0,'<engine>/scripts'); import article_evidence as e; \
print(json.dumps(e.resolve_hero_image('<manager-root>', '<2-4 word query>'), indent=2, sort_keys=True))" \
  > <package>/hero-image.json
```

Then run `e.inject_hero(<manager-root>, article_text, json.load(open(hero_json)))` on the
final article file. The injector puts `![title](image_url)` and the italic credit
`*Image: [title](source_url) by author, licensed under [license](license_url).*` directly
under the H1/H3 block. Screen the candidate image before committing: Commons returns
buildings and documents that match a query word but show the wrong subject at feed size.

## Gate conditions worth knowing before drafting

- **Narrative `cold_open`**: the first prose paragraph (image lines, the italic credit and any
  `>` blockquote are skipped) needs a scene word OR a digit/`$`/`%` OR `is|was|were`. A factual
  opener with no verb of being and no number fails.
- **Narrative `spine_tension`**: a but/yet/however/although/while/despite/the tension/the
  problem is/what makes this/why does/how can clause inside the FIRST THREE prose paragraphs,
  and those paragraphs must total <= 250 words. Merging a loose one-sentence paragraph into the
  paragraph above is often what restores the spine after an edit split it.
- **Structure gate**: the bio paragraph must link Medium, X and LinkedIn. Take the LinkedIn URL
  from the site's own links page rather than guessing a handle.
- **Structure gate `NEG_ANTITHESIS`**: fires on `not ... but|yet|rather|instead` within about ten
  words. "does not guarantee event order, recommends tracking ... rather than" trips it; split
  into two sentences and the phrase passes.
- **anti-slop**: counters scan fenced code blocks. A label such as `invented example, not an
  audit` inside a ```text block increments `not_but_count`. Phrase block labels without
  `, not a/an/the`. Likewise "a retention period longer than the source queue's" trips
  `source_framing` on the bare words `the source` — say "the original queue".
- `---` separators cost 2 on `short_standalone_paragraphs` but do not add an issue, so the
  required footer is safe.

## Rating prompt assembly

Build the prompt from the article file plus the FULL text of every cited source, framed by
markers, and ask for YAML only: `outcome`, `gates`, `scores`, `findings`, `summary`. Tell the
rater that the TLDR blockquote, hero line and credit, read-next line, bio and share line are
frozen by the controller and out of scope. A truncated source excerpt produces "unsupported"
findings on claims that are in fact documented.

Reuse one builder script per run (article path as argv) so a corrected article re-rates from
the same prompt with only the article swapped.

## Reconciling a concurrent healer

When `weekly_article_heal` has written a higher version while you were working:

1. `diff -u` its article against yours and read `heal-decision.json` for the rounds it took.
2. Keep its genuine improvements (extra sourced mechanism, tighter closing) and restore any
   lines it reintroduced that an independent rater or reviewer had already flagged.
3. Re-run the deterministic gates on the reconciled file, rate it once, and let that pair be
   the highest N. Do not leave its rating as the newest while your article is newer, and do not
   delete its files: the record of what happened is part of the package.
