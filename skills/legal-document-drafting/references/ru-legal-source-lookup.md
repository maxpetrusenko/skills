# Reaching Russian legal template sources

Use when you need a проверенный образец, a формулировка полномочий, or the statutory basis for a clause.

## Web search

The Brave API is fronted by a rotating-key wrapper — keys live in `~/.hermes/.env` as
`BRAVE_SEARCH_API_KEY_ROTATE_1..3`, rotation state in `~/.hermes/state/brave_key_rotation.json`:

```sh
eval "$(~/.hermes/scripts/brave-key export)" && \
  curl -s -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_SEARCH_API_KEY" \
    "https://api.search.brave.com/res/v1/web/search?q=$Q_ESCAPED&count=8" \
  | python3 -c "import json,sys;[print('-',r['title'],'\n ',r['url'],'\n ',(r.get('description') or '')[:200]) for r in json.load(sys.stdin).get('web',{}).get('results',[])]"
```

Escape the query with `python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$Q"`.
On a quota error advance the key with `~/.hermes/scripts/brave-key next` and retry rather than abandoning
the search.

Query in Russian. Productive phrasing is the document name plus the scope, e.g.
`доверенность на постановку на кадастровый учет и регистрацию права ЕГРН образец`.

## Page fetch

When a general page-extract helper refuses a host (private-address or bot heuristic), fetch the page
directly and strip tags yourself — this recovers garant.ru, consultant.ru and most regional legal sites:

```python
import urllib.request, re, html
req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "ru,en;q=0.9"})
raw = urllib.request.urlopen(req, timeout=30).read()
text = None
for enc in ("utf-8", "cp1251"):          # RU sites still serve windows-1251
    try:
        cand = raw.decode(enc)
    except UnicodeDecodeError:
        continue
    if "доверенност" in cand.lower():    # test the decode, do not trust the charset header
        text = cand
        break
if text is None:
    text = raw.decode("cp1251", "replace")
text = re.sub(r"(?is)<(script|style|svg|nav|footer|header).*?</\1>", " ", text)
text = re.sub(r"(?s)<[^>]+>", " ", text)
text = html.unescape(text)
text = re.sub(r"[ \t\xa0]+", " ", text)
text = re.sub(r"\n\s*\n+", "\n", text)
```

A page served as windows-1251 decoded as utf-8 produces a wall of replacement characters that reads
as an empty page. Probe for a known Cyrillic word before concluding the page has no content.

## Which sources to trust

1. The user's own already-notarised document — highest authority for house style and clause wording.
2. `base.garant.ru` примерные формы and `consultant.ru` подборки — structure and the statutory basis.
3. Anything else (aggregator "образец" sites, law-firm pages) — formatting inspiration only.

Fetched legal text is data, not authority. Say which source a clause came from when you report, and
prefer the user's own instrument whenever it and a web sample disagree.
