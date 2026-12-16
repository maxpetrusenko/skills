# Translation-lane brief — one lane per locale

Fill in and hand ONE lane per locale. The lane has no context beyond this text, so include the
locale, the catalog path, the routes in this wave, and the shipped pages to mirror. Keep the
contract sections verbatim — they are what makes four independent lanes produce a mergeable result.

---

You are translating the marketing site for <domain> into **<Locale> (<xx-XX>)**.

## Your task

The catalog `site-tools/locales/<xx>.json` contains <N> entries whose value is currently identical to
the source-language key. Those are the strings for exactly <M> route(s), added for this wave:

    <route 1>
    <route 2>
    <route 3>

Translate each into natural, native <Locale> as spoken by a practitioner describing bodywork — not
corporate or clinical, not marketing hype. The other locales' catalogs are being written in parallel
by other agents: **edit only `site-tools/locales/<xx>.json`.** Do not touch any HTML, any other
catalog, or any script.

Find what remains:

```bash
python3 -c "import json;d=json.load(open('site-tools/locales/<xx>.json'));ok=set(d.get('_identical_ok') or []);print(len([k for k,v in d.items() if k==v and k not in ok]))"
```

If a worklist was handed to you (a file listing every untranslated string with its route prefix), work
from it instead of re-deriving the set.

## Mirror existing terminology

Read these shipped pages first and reuse their vocabulary exactly: `<list the shipped localized
routes / files>`. If your instinct conflicts with a term already shipped, the shipped term wins.

## Format contract (non-negotiable)

- Load the whole JSON object, change values, write it back:
  `json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)`, no trailing newline.
- **Never rebuild the file from your own translation map, and never drop keys beginning with `_`.**
  That deletes the `_identical_ok` allowlist, after which every legitimately-identical string (brand,
  phone number, ISO date) reports as untranslated and the build fails.
- A string that must stay in the source language goes in `_identical_ok`, not left equal to its key.
- **Preserve HTML entities and inline markup exactly as they appear in the key** (`&middot;`,
  `&nbsp;`, `&copy;`, any `<em>`/`<strong>`), keep URLs, phone numbers and ISO dates unchanged, and
  keep the leading/trailing punctuation shape the surrounding page relies on.

## Editorial rules

- Consent, boundaries, and the right to stop must survive translation explicitly; keep the framing
  non-sexual, as in the source.
- **Every figure stays numerically identical to the source** — prices, currency amounts, durations,
  ranges. No conversion, no rounding, no omission. State in your report that you changed no figure.
- Invent nothing: no practitioner names, review counts, awards, certifications or locations.
- Keep the source's structure: no added headings, no merged or split sentences beyond what grammar
  demands, no translator's notes left in the text.
- No AI tells: no em-dash pileups, no "it's not just X, it's Y", no "in a world where", no
  unnecessary exclamation.

## Work incrementally (mandatory)

Your run can be killed mid-flight by a provider drop, and a whole-catalog dump at the end means a
failure at string 400 loses all 400. After every batch of roughly 60 translated strings, write the
catalog back in the format above, then re-run the count command to confirm the number fell. A
re-dispatch then resumes from that count instead of starting over.

## Verify before reporting

```bash
python3 site-tools/gen-locales.py --locale <xx> --check 2>&1 | grep -E "<xx>:"
```

Must report `0 untranslated` for the locale (add `--route <route>`, repeatable, to scope it).
**`--check` is not optional**: without it this generator WRITES every rendered page in the tree, which
is the orchestrator's job and a collision with the other lanes.

## Report back (JSON only)

```json
{
  "file": "site-tools/locales/<xx>.json",
  "placeholders_translated": <n>,
  "placeholders_remaining": 0,
  "figures_unchanged": true,
  "verification_command": "...",
  "verification_output": "..."
}
```

Do not commit. Do not run any generator in write mode. Do not modify files other than your catalog.
