# Reddit Deep Research — Verified Quote Extraction

## Context

When the task requires verified community experience (not just search snippets), standard `research.sh` deep mode is insufficient. Reddit's JS-rendered pages and aggressive nav chrome mean you need a purpose-built extraction + citation pipeline.

## When to Use This

- User wants direct quotes with URL + subreddit + post title (e.g., "grounded in Reddit experience")
- At least 15 distinct sources required, all verifiable
- Claims must be attributed to specific posters with upvote counts and comment context
- Assessment-style research where a single fabricated URL would be catastrophic

## The Full Workflow

### Step 1 — Search for Reddit URLs

Use Brave with `site:reddit.com` operator. Brave's `site:` works fine for reddit.com via scrapling (unlike some domains).

```bash
SCRIPT_DIR="$HOME/Desktop/Projects/skills/skills/search/scripts"
$SCRIPT_DIR/search.sh '{"query": "site:reddit.com dataannotation starter assessment pass tips", "max_results": 10}'
```

Run multiple query variants in parallel:
- `site:reddit.com dataannotation starter assessment pass`
- `site:reddit.com dataannotation ban reasons rejected`
- `site:reddit.com/r/beermoney dataannotation`
- `site:reddit.com/r/WorkOnline dataannotation`
- `site:reddit.com/r/DataAnnotationTech dataannotation`
- `site:reddit.com dataannotation earnings pay rate hourly`

Collect ~10–15 URLs across all queries, dedupe by URL.

### Step 2 — Batch Extract with scrapling

Use MD5 hash of URL as filename to avoid path issues:

```bash
SCRAPLING="$HOME/.browser-use-env/bin/scrapling"
OUTDIR="/tmp/da_reddit_$(date +%Y%m%d)"
mkdir -p "$OUTDIR"

URLS=(
  "https://www.reddit.com/r/WFHJobs/comments/1kj0e5d/any_tips_on_passing_the_data_annotation_entry_test/"
  "https://www.reddit.com/r/DataAnnotationTech/comments/1ifhzct/how_does_one_pass_the_starter_assessments/"
  # ... more URLs
)

for url in "${URLS[@]}"; do
  fname=$(echo "$url" | md5sum | cut -d' ' -f1)
  $SCRAPLING extract stealthy-fetch "$url" "$OUTDIR/post_$fname.txt" --ai-targeted 2>/dev/null
  sleep 1  # be polite
done
```

- `--ai-targeted` strips nav chrome and ads
- Use `stealthy-fetch` (not plain `get`) for Reddit — it handles the JS-rendered shell
- Always `sleep 1` between requests to avoid rate limiting

### Step 3 — Map MD5-Hashed Files Back to Source URLs

This is the critical step that standard research workflows skip. File names are anonymous MD5 hashes — you must build a map.

```python
import os, hashlib

outdir = "/tmp/da_reddit_20260811"

url_list = [
    ("https://www.reddit.com/r/WFHJobs/comments/1kj0e5d/any_tips_on_passing_the_data_annotation_entry_test/", "WFHJobs", "Any tips on passing the Data Annotation Entry Test?"),
    # (url, subreddit, title)
]

def url_to_hash(url):
    return hashlib.md5(url.encode()).hexdigest()

hash_to_meta = {url_to_hash(url): (url, sub, title) for url, sub, title in url_list}

for fname in os.listdir(outdir):
    if not fname.endswith('.txt'): continue
    h = fname.replace('post_', '').replace('.txt', '')
    url, sub, title = hash_to_meta.get(h, ("unknown", "unknown", "unknown"))
    content = open(os.path.join(outdir, fname)).read()
    print(f"{fname} -> {url}")
```

### Step 4 — Read Content and Extract Quotes

Reddit pages have heavy nav chrome. Key insight: the post author's Reddit handle and `Xy ago` timestamps appear inside the content. Find the `### Comments Section` marker — everything before it is the post body, everything after is comments.

```python
# Strip Reddit chrome — find actual post body
lines = content.split('\n')
post_lines = []
in_post = False
skip_terms = ['Skip to main content', 'Open menu', 'Open navigation',
              'Go to Reddit', 'Sign Up', 'Log In', 'Expand user menu',
              'Go to r/', 'ClickUp', 'shopify', 'Promoted', '•']

for line in lines:
    if any(x in line for x in skip_terms): continue
    # The post author line looks like: "username\n3y ago\nPost title"
    if any(marker in line for marker in ['y ago', 'day ago', 'month ago']) and '/' in line:
        in_post = True
        continue
    if in_post and line.strip():
        post_lines.append(line.strip())

post_text = ' '.join(post_lines)
```

For deeply nested comment threads (as in r/WFHJobs ban posts), read line offsets explicitly rather than trying to parse programmatically:

```bash
# Use read_file with offset/limit for precise control
# e.g., read lines 1-100 of the file to see the post + top comments
python3 -c "
from hermes_tools import read_file
r = read_file('/tmp/da_reddit/post_abc123.txt', offset=1, limit=100)
print(r['content'])
"
```

### Step 5 — Verify Quote-Action Connection

For each claim, confirm the quote actually supports the attributed action/advice. Common failure modes:
- Quote is from a commenter, not the post author — mark accordingly
- Quote is aspirational ("I hope to...") not proven ("I did...")
- Quote is deleted `[deleted]` account — treat as unverified
- Post is locked/removed — check the Reddit API `.json` endpoint as fallback

Reddit `.json` fallback for deleted/removed posts:
```
https://www.reddit.com/r/subreddit/comments/postid/.json
```
This returns the post object including author, title, and selftext even if the HTML page is gutted.

## Output Format for Assessment-Style Research

```
[SOURCE N — CONSENSUS or SINGLE-REPORT]
CLAIM: <one sentence>
QUOTE: "<exact text from post>"
SUBREDDIT: r/subredditname
TITLE: <post title>
URL: <full reddit.com URL>
```

Tag CONSENSUS only when the same advice appears across 3+ independent posts with no contradictory evidence. Otherwise mark SINGLE-REPORT.

## Key Differences from Standard Deep Research

| Aspect | Standard research.sh | Reddit deep research |
|---|---|---|
| Goal | Overview/synthesis | Verified attributed quotes |
| Sources | Any web page | Reddit posts + comment threads |
| Extraction | Snippets or full page | Full post + comment context |
| Citation | URL + title | URL + subreddit + title + username + date |
| Verification | Plausibility check | Quote actually in source |
| Volume | 5-10 results | 15-20 distinct sources |

## scrapling vs research.sh for Reddit

- `research.sh deep=true` works for Reddit if you're OK with snippet-level content
- For verified quotes, use the batch scrapling workflow above
- Reddit's JS-rendering means plain `curl` or `get` often returns the logged-out shell
- Always use `stealthy-fetch --ai-targeted` for reddit.com URLs

## Reddit-Specific Anti-Bot Notes

- Reddit redirects logged-out users to the campaign/login wall
- scrapling `stealthy-fetch` handles this correctly (returns rendered content)
- Old.reddit.com is NOT a reliable fallback — many subreddits disable it
- Reddit `.json` API endpoint (`/r/subreddit/comments/id/.json`) returns structured JSON without JS rendering — useful for deleted posts
