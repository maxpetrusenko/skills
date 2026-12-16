#!/usr/bin/env python3
"""audit-jsonld.py — inventory + contract probe over a site's JSON-LD.

Read-only. Point it at a repo's site dir, a built output dir, or saved live HTML.

  python3 audit-jsonld.py <dir> [--forbidden maxpetrusenko] [--json out.json]

Reports, aggregated per file:
  PARSE            block does not json.loads (the "Unparsable structured data" class)
  NO_CONTEXT       page graph has NO @context on any node (checked per PAGE, never per
                   node — nested nodes legitimately omit @context, and a per-node check
                   fires hundreds of phantom hits on a healthy site)
  MISSING_REQ      missing required property for a supported type
  DUP_TYPE         same entity type twice on one page
  MULTI_AGGREGATE  more than one AggregateRating for one entity (GSC "multiple
                   aggregate ratings")
  RELATIVE_URL     relative or fragment-only value in url/@id/item/image/logo/sameAs
  PLACEHOLDER      TODO/TBD/"Replace with"/"First name"/placeholder date/example.com etc.
  BAD_DATE         non-ISO date, or datePublished > dateModified
  DEPRECATED_TYPE  type Google retired (HowTo, ClaimReview, Course carousel, ...)
  FORBIDDEN        the --forbidden string appears in a block (brand-isolation check)

Exit 0 = nothing found, 1 = findings. Field-exercised against live production trees
for PARSE, MISSING_REQ, RELATIVE_URL, DUP_TYPE, PLACEHOLDER, BAD_DATE. The remaining
rules are the contract in references/jsonld-structured-data-ci-gate.md — widen them
there, not here, so the gate design stays in one place.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

LDJSON_RE = re.compile(
    r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', re.DOTALL | re.IGNORECASE
)

# Required properties for the types Max's sites actually emit (GSC-graded subset).
REQUIRED = {
    "BlogPosting": ["headline", "datePublished", "author", "image"],
    "Article": ["headline", "datePublished", "author", "image"],
    "FAQPage": ["mainEntity"],
    "Question": ["name", "acceptedAnswer"],
    "Answer": ["text"],
    "Organization": ["name", "url"],
    "WebSite": ["name", "url"],
    "Person": ["name"],
    "Service": ["name"],
    "ProfessionalService": ["name"],
    "Offer": ["price"],
    "Review": ["itemReviewed", "reviewRating", "author"],
    "Rating": ["ratingValue"],
    "AggregateRating": ["ratingValue"],
    "BreadcrumbList": ["itemListElement"],
    "ListItem": ["position", "name"],
    "Course": ["name", "description", "provider"],
    "CourseInstance": ["courseMode"],
    "Place": ["address"],
    "PostalAddress": ["addressLocality"],
    "ContactPoint": ["contactType"],
    "WebPage": ["name", "url"],
    "ProfilePage": ["mainEntity"],
    "LocalBusiness": ["name", "address"],
    "ItemList": ["itemListElement"],
    "ImageObject": ["url"],
    "Event": ["name", "startDate", "location"],
    "VideoObject": ["name", "thumbnailUrl", "uploadDate"],
}

DEPRECATED = {
    "HowTo", "ClaimReview", "EstimatedSalary", "VehicleListing", "LearningVideo",
    "SpecialAnnouncement", "BookActions", "PracticeProblem",
}

DUPLICATE_SENSITIVE = {
    "FAQPage", "WebSite", "Organization", "Person", "LocalBusiness", "BlogPosting",
    "AggregateRating", "ProfilePage",
}

URL_KEYS = ("url", "@id", "sameAs", "item", "image", "logo", "thumbnailUrl", "contentUrl")

PLACEHOLDER_RE = re.compile(
    r"(TODO|TBD|PLACEHOLDER|lorem ipsum|Replace with|First name|Your Name|"
    r"YYYY-MM-DD|20\d\d-MM-DD|example\.com|localhost|\bXXX\b)",
    re.IGNORECASE,
)

ISO_DATE_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?)?$"
)


def nodes(obj):
    """Yield every dict in the JSON-LD payload."""
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from nodes(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from nodes(v)


def types_of(node):
    t = node.get("@type")
    if isinstance(t, str):
        return [t]
    if isinstance(t, list):
        return [x for x in t if isinstance(x, str)]
    return []


def as_list(value):
    return value if isinstance(value, list) else [value]


def audit_file(path, forbidden=None):
    findings = []

    def add(rule, detail):
        findings.append((rule, detail))

    try:
        html = open(path, encoding="utf-8", errors="replace").read()
    except OSError as exc:
        return [("READ_ERROR", str(exc))]

    blocks = LDJSON_RE.findall(html)
    page_nodes = []
    has_context = False

    for i, block in enumerate(blocks):
        try:
            obj = json.loads(block)
        except Exception as exc:
            add("PARSE", f"block #{i}: {exc}")
            continue
        if forbidden and forbidden.lower() in block.lower():
            add("FORBIDDEN", f"block #{i} contains {forbidden!r}")
        for node in nodes(obj):
            if "@context" in node:
                has_context = True
            page_nodes.append(node)

    if blocks and not has_context:
        add("NO_CONTEXT", f"{len(blocks)} block(s), no @context anywhere in the page graph")

    type_counts = collections.Counter()
    aggregate_by_entity = collections.Counter()

    for node in page_nodes:
        for t in types_of(node):
            type_counts[t] += 1
            if t in DEPRECATED:
                add("DEPRECATED_TYPE", t)
            for prop in REQUIRED.get(t, []):
                if node.get(prop) in (None, "", [], {}):
                    add("MISSING_REQ", f"{t}.{prop}")
        if "AggregateRating" in types_of(node):
            aggregate_by_entity[id(node.get("itemReviewed", node))] += 1
        for key in URL_KEYS:
            for value in as_list(node.get(key)):
                if isinstance(value, str) and (value.startswith("/") or value.startswith("#")):
                    add("RELATIVE_URL", f"{key}={value}")
                elif isinstance(value, str) and PLACEHOLDER_RE.search(value):
                    add("PLACEHOLDER", f"{key}={value[:60]}")
                elif isinstance(value, str) and key == "logo" and value.endswith(".svg"):
                    add("PLACEHOLDER", f"logo is SVG (needs a raster image): {value}")
        for key, value in node.items():
            if isinstance(value, str) and key not in URL_KEYS and PLACEHOLDER_RE.search(value):
                add("PLACEHOLDER", f"{key}={value[:60]}")
        for date_key in ("datePublished", "dateModified", "uploadDate", "startDate"):
            value = node.get(date_key)
            if isinstance(value, str) and not ISO_DATE_RE.match(value):
                add("BAD_DATE", f"{date_key}={value[:32]}")
        published, modified = node.get("datePublished"), node.get("dateModified")
        if isinstance(published, str) and isinstance(modified, str) and published[:10] > modified[:10]:
            add("BAD_DATE", f"datePublished {published[:10]} > dateModified {modified[:10]}")

    if aggregate_by_entity and max(aggregate_by_entity.values(), default=0) > 1:
        add("MULTI_AGGREGATE", "one entity carries >1 AggregateRating")

    for t, count in type_counts.items():
        if count > 1 and t in DUPLICATE_SENSITIVE:
            add("DUP_TYPE", f"{t} x{count}")

    return findings


def collect_files(targets):
    files = []
    for target in targets:
        if os.path.isfile(target):
            if target.endswith(".html"):
                files.append(target)
        else:
            files += glob.glob(target.rstrip("/") + "/**/*.html", recursive=True)
    return [f for f in sorted(set(files)) if "node_modules" not in f and "/.git/" not in f]


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("targets", nargs="+")
    parser.add_argument("--forbidden", default=None,
                        help="string that must not appear in any block (brand isolation)")
    parser.add_argument("--json", dest="json_out", default=None)
    args = parser.parse_args(argv)

    files = collect_files(args.targets)
    if not files:
        print(f"audit-jsonld: FAIL — no html files under {args.targets}", file=sys.stderr)
        return 1

    report = {}
    totals = collections.Counter()
    for path in files:
        found = audit_file(path, forbidden=args.forbidden)
        if found:
            report[path] = [{"rule": r, "detail": d} for r, d in found]
            for r, _ in found:
                totals[r] += 1

    print(f"audit-jsonld: {len(files)} html files, {len(report)} with findings")
    for rule, count in totals.most_common():
        print(f"  {rule:16s} {count:5d}")
    for path, items in report.items():
        for item in items[:6]:
            print(f"    {path}: {item['rule']}: {item['detail']}")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as handle:
            json.dump({"files": len(files), "totals": dict(totals), "report": report},
                      handle, indent=2)
        print(f"report: {args.json_out}")

    return 1 if report else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
