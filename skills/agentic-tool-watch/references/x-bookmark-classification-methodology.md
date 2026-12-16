# X Bookmark Classification Methodology

Last updated: 2026-05-24

## When to use this reference

During X bookmark learning cron runs, the pre-run scanner (`x_bookmark_learning_scan_cron.py`) may classify some items as non-actionable. Always verify by reading the raw bookmarks JSON directly and applying the classification taxonomy below.

## Pre-run scanner verification

1. Read the raw JSON at `raw_path` from the scanner output:
   ```bash
   read_file <raw_path>
   ```
2. If `items: []` and `actionable: 0` but `fetched > 0`, manually classify the raw bookmarks.
3. Cross-reference bookmark timestamps against existing reference file dates (e.g., `browserbase-browse-cli-browsesh-2026-05-22.md` covers items up to May 22).

## Classification taxonomy

| Category | Signal | Action |
|----------|--------|--------|
| **News / opinion / educational** | Tweet is a review, analysis, tutorial, announcement, or opinion about AI/tools | Skip |
| **Already evaluated** | Tool/repo already has a dated reference file in `references/` | Skip with note |
| **Hard blocked** | Pentesting, reverse-engineering, credential searching, exploit tools | List as blocked per skill rule #10 |
| **Hermes-internal** | Tweet about Hermes Agent features, SOUL.md, org charts | Skip (not external tools) |
| **Borderline** | SaaS platform (not CLI), model release (not installable), single SKILL.md in someone's repo | Inspect URL briefly; likely skip |
| **Genuinely actionable** | Installable CLI/package with public source, versioned, safe sandbox path | Trial per skill levels |

## URL resolution without browser

For t.co links when browser/gstack is unavailable:

```bash
# Resolve redirect and extract title + OG URL
curl -sL --max-time 10 '<t.co-url>' -o /tmp/tco_temp.html
python3 -c "
from html.parser import HTMLParser
class TitleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ''
    def handle_starttag(self, tag, attrs):
        if tag == 'title': self.in_title = True
    def handle_data(self, data):
        if self.in_title: self.title += data
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title = False
with open('/tmp/tco_temp.html') as f:
    parser = TitleParser()
    parser.feed(f.read())
    print('Title:', parser.title.strip()[:200])
"
# Extract og:url to find the real destination
grep -oP 'property="og:url"[^>]*content="\K[^"]*' /tmp/tco_temp.html | head -1
```

## Pitfalls

- A tweet linking to a GitHub repo that turns out to be a single SKILL.md (not a standalone tool) is not actionable.
- YC-backed SaaS products (Memory Store, etc.) are not sandbox-trialable without accounts.
- Model releases (SkyClaw, Gemini Spark) are not installable tools; they're model provider evaluation candidates.
- Timestamps matter: if a reference file from May 22 covers Browserbase, a May 20 bookmark about the same topic is a duplicate.
