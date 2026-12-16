#!/usr/bin/env python3
"""Build clean Medium-ready copy-source HTML directly from a story-first markdown draft.

WHY: Medium's paste handler flattens rich HTML with heavy CSS into plain paragraphs.
Serve the article as bare semantic HTML (h1/h2/h3/p/img/a/em/strong/ul, zero classes,
absolute image URLs) so Medium converts headings/images/links into real blocks on paste.

This variant takes the source-of-truth markdown draft (article-vN.md) as input, unlike
`templates/medium-copy-source-builder.py` which consumes an HTML mirror page. Use this
when the article lives in medium-automation/articles/<slug>/ as markdown (the normal
pipeline case); use the template only when the only source is the maxpetrusenko.com
mirror HTML.

EDIT THESE per article:
  SRC            = path to the markdown draft (prefer article-medium.md, the latest version)
  DST            = temp deploy dir, e.g. /tmp/<slug>-copy-v1/medium/<slug>
  BASE           = absolute URL where the copy-source will be deployed, ending with '/'
  CANONICAL_URL  = the canonical link for the Medium story

DEPLOY (after editing):
  cd /Users/maxpetrusenko/Desktop/Projects/maxpetrusenko.com/nextjs
  wrangler pages deploy <parent of DST> --project-name maxpetrusenko-nextjs \
      --branch want-mgmt-previews
  # verify: curl -sL <BASE> ; every image URL in the page returns 200
"""
import re, os, shutil, collections

SRC = "/path/to/articles/<slug>/article-medium.md"
DST = "/tmp/<slug>-copy-v1/medium/<slug>"
BASE = "https://want-mgmt-previews.maxpetrusenko-nextjs.pages.dev/medium/<slug>/"
CANONICAL_URL = "https://www.maxpetrusenko.com/medium/<slug>/"

md = open(SRC).read()
lines = md.splitlines()


def inline(t):
    # links first so markdown inside link text isn't double-mangled
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t


out = []
in_list = False
for line in lines:
    stripped = line.strip()
    if not stripped:
        if in_list:
            out.append("</ul>")
            in_list = False
        continue
    if stripped.startswith("```"):
        continue
    if stripped.startswith("### "):
        out.append(f"<h3>{inline(stripped[4:])}</h3>")
    elif stripped.startswith("## "):
        out.append(f"<h2>{inline(stripped[3:])}</h2>")
    elif stripped.startswith("# "):
        out.append(f"<h1>{inline(stripped[2:])}</h1>")
    elif stripped.startswith("![") and "](assets/" in stripped:
        alt = stripped[2:].split("](", 1)[0]
        src = stripped.split("](", 1)[1].rstrip(")")
        abs_src = BASE + src if src.startswith("assets/") else src
        out.append(f'<img src="{abs_src}" alt="{alt}">')
    elif stripped.startswith("- "):
        if not in_list:
            out.append("<ul>")
            in_list = True
        out.append(f"<li>{inline(stripped[2:])}</li>")
    else:
        if in_list:
            out.append("</ul>")
            in_list = False
        out.append(f"<p>{inline(stripped)}</p>")
if in_list:
    out.append("</ul>")

body = "\n".join(out)

copy_block = '''<button id="selectBody" style="margin:0 0 24px;padding:10px 16px;font:13px/1.4 ui-sans-serif,system-ui,sans-serif;background:#7a3b12;color:#fff;border:0;border-radius:6px;cursor:pointer;">Select article body</button>
<button id="copyHtml" style="margin:0 0 24px;padding:10px 16px;font:13px/1.4 ui-sans-serif,system-ui,sans-serif;background:#333;color:#fff;border:0;border-radius:6px;cursor:pointer;">Copy as HTML</button>
<script>
function selectBody(){
  var range = document.createRange();
  range.setStartBefore(document.querySelector('h1'));
  var main = document.querySelector('h1').parentElement;
  range.setEndAfter(main.lastElementChild);
  var sel = window.getSelection();
  sel.removeAllRanges();
  sel.addRange(range);
}
document.getElementById('selectBody').addEventListener('click', selectBody);
document.getElementById('copyHtml').addEventListener('click', function(){
  var main = document.querySelector('h1').parentElement;
  var range = document.createRange();
  range.setStartBefore(document.querySelector('h1'));
  range.setEndAfter(main.lastElementChild);
  var clone = range.cloneContents();
  var div = document.createElement('div');
  div.appendChild(clone);
  var html = div.innerHTML;
  navigator.clipboard.write([new ClipboardItem({'text/html': new Blob([html], {type: 'text/html'})})]).then(function(){
    document.getElementById('copyHtml').textContent = 'Copied!';
  }).catch(function(){
    selectBody();
    document.execCommand('copy');
    document.getElementById('copyHtml').textContent = 'Copied (fallback)';
  });
});
</script>
'''

canonical_line = f'<p><em>This story originally appears at <a href="{CANONICAL_URL}">maxpetrusenko.com</a>.</em></p>'

html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{re.sub(r"<[^>]+>", "", re.match(r"<h1>(.*?)</h1>", body).group(1))}</title>
</head>
<body>
{copy_block}
{body}
{canonical_line}
</body>
</html>
'''

os.makedirs(DST, exist_ok=True)
with open(os.path.join(DST, "index.html"), "w") as f:
    f.write(html)

# copy assets alongside (images referenced as assets/... in markdown)
assets_src = os.path.join(os.path.dirname(SRC), "assets")
if os.path.isdir(assets_src):
    shutil.copytree(assets_src, os.path.join(DST, "assets"), dirs_exist_ok=True)

print("written:", DST)
tags = re.findall(r"<(h1|h2|h3|p|img|a|em|strong|ul|li|code)[ >]", html)
print(collections.Counter(tags))
print("classes:", len(re.findall(r'class="', html)))
