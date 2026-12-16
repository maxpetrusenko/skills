# Lifting the requirement table into data

Use when a structured-data gate answers Google with "require this property on this `@type`", when a
site's gate carries its own hardcoded per-type dict, or when a GSC notice reports a missing field the
gate does not know about. The goal is one shared requirement file every site consumes, so the next
notice is a data edit rather than a per-repo code change (SKILL.md rule 38).

## The file

```toml
# sd-required.toml — canonical beside the validator; vendored verbatim into consumers
info_types = ["FAQPage", "BreadcrumbList"]        # reported, never blocking

[[types]]
name = "Offer"
required = ["price", "priceCurrency", "availability"]
recommended = ["validFrom", "priceValidUntil", "url"]

[[positions]]                                      # position-aware, so a Place inside areaServed is
parent = "Event"                                   # not graded as a top-level entity (rule 17)
property = "location"
  [[positions.children]]
  type = "Place"
  required = ["name", "address"]
```

Generate it from the existing in-code literals with `ast` rather than retyping it: parse the module,
lift the dicts, emit TOML, then assert entry-for-entry equality against the code table. A hand-copied
table is a second source of truth from the day it is written.

## The loader (the ratchet)

Place it AFTER both tables are defined, so it rebinds them last:

```python
_SHARED = _load_shared_required_table()
if _SHARED is not None:
    REQUIRED_PROPS, POSITION_REQUIRED, INFO_TYPES = _SHARED
```

with, inside the loader:

- path from `os.environ.get("SD_REQUIRED_TABLE")` or the validator's own directory (use
  `os.path.dirname(os.path.abspath(__file__))` — do not assume `pathlib.Path` is imported in a
  stdlib-only script that uses `os.path` throughout);
- a missing file or a parse error prints a one-line fallback notice and returns `None` (never a hard
  exit: a consumer without the file must still run);
- **the ratchet check** — for every in-code type, the shared row must exist and its required set must
  be a SUPERSET of the in-code one. Anything missing or looser prints
  `shared table drops or loosens ['<Type>']; refusing it` and returns `None`. Equal counts are not a
  sufficient guard: a table that trades one type for another passes a length test.

Severity mapping is part of the data's contract: `required` → error band (Google "critical"),
`recommended` → warn band (Google "non-critical"), `info_types` → reported. Without that mapping a
notice cannot be compared against the gate's own verdict.

## The three proofs

Run one real surface (dir mode, `--report-only`, `--json` out) and compare findings, not exit codes —
the delta is the evidence.

```bash
# 1. faithful extraction: identical findings with the in-code tables and with the shared file
python3 sd-check.py --config <repo>/.github/scripts/sd-gate.toml --dir <repo>/site \
    --site <name> --report-only --json /tmp/sd-base.json            # SD_REQUIRED_TABLE unset
SD_REQUIRED_TABLE=<canonical>/sd-required.toml python3 sd-check.py --config ... --json /tmp/sd-data.json
#   -> same finding count, same signatures (measured 1250 vs 1250)

# 2. tightening: add one property to one type in a COPY and prove new findings appear
#    (regex the [[types]] block for `name = "Offer"`, append ', "url"' to its required list)
SD_REQUIRED_TABLE=/tmp/sd-tight.toml python3 sd-check.py --config ... --json /tmp/sd-tight.json
#   -> measured 1280 findings / errors 115 -> 145, e.g.
#      missing-required | /<route> | Offer is missing the required property url

# 3. weakening: drop a required property -> the loader must REFUSE and fall back
SD_REQUIRED_TABLE=/tmp/sd-weak.toml python3 sd-check.py --config ... --json /tmp/sd-weak.json
#   -> "shared table drops or loosens ['Offer']; refusing it" + the baseline count back
```

Compare signatures, not just counts:

```python
import json
def sig(p):
    f = json.load(open(p)).get("findings") or []
    return {f"{x.get('code')}|{x.get('route')}|{x.get('message','')[:70]}" for x in f}
new = sorted(sig("/tmp/sd-tight.json") - sig("/tmp/sd-base.json"))
```

Guard the outputs of steps 1 and 3 with an assertion on the COUNT (`assert len(a) == len(b)`), and in
step 3 assert the refusal string appeared — a silent fallback and a successful load look identical in
the findings alone.

## Migrating a consumer

1. Vendor the canonical file and the validator in the same pass, and record its hash in the consumer's
   pins (SKILL.md, vendoring rules).
2. Point the local gate (a repo may have a smaller site-specific checker) at the shared file instead of
   its own dict; keep its local rows as the fallback, not the authority.
3. Diff the finding counts before and after — a consumer that gains types can gain findings, so treat
   any increase as a real coverage gain to triage (report-only first, rule 8) rather than a regression,
   and record that count in the PR body.
4. Retire the local one-off check that the shared row now covers in the SAME pass. Two checks for one
   property drift apart, and the one nobody re-reads is the one that goes stale.
5. Sweep every property: a table mismatch is an estate-wide class, and grading only the repo where the
   notice arrived is how the next site gets the same email.
