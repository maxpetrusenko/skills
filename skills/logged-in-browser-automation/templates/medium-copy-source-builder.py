#!/usr/bin/env python3
"""Build a clean Medium-ready copy-source from an existing article HTML page.

WHY: Medium's paste handler flattens rich HTML that carries heavy CSS (drop caps,
styled divs, inline styles) into plain paragraphs. Serving the article as clean
semantic HTML (h1/h2/p/img/a, zero CSS classes, absolute image URLs) makes Medium
convert headings/images/links into real blocks on paste.

USED FOR: the hosted copy-source behind the mini paste worker (see
references/medium-schedule-flow.md and the Medium Paste Worker Recipe in SKILL.md).

EDIT THESE per article:
  SRC  = path to the article HTML (mirror page or generated preview)
  DST  = temp deploy dir, e.g. /tmp/<slug>-copy-v1/medium/<slug>
  BASE = absolute URL where the copy-source will be deployed, ending with '/'
  TITLE_TEXT = exact h1 title (used to dedupe a repeated h1)
  SUBTITLE_TEXT = exact subtitle string (used to dedupe a repeated subtitle block)
  READ_NEXT_TITLE / READ_NEXT_URL = "Read next" link at the bottom
  CANONICAL_URL = the canonical link for the Medium story
  REMOVE_DIRECT_ANSWER = True removes the anti-pattern "Direct answer:" opener block

DEPLOY (after editing):
  cd /Users/maxpetrusenko/Desktop/Projects/maxpetrusenko.com/nextjs
  wrangler pages deploy <parent of DST> --project-name maxpetrusenko-nextjs \
      --branch want-mgmt-previews
  # verify: curl -sL <BASE> ; wait a few seconds for alias propagation
"""
import re, os, shutil

SRC = "/path/to/article/index.html"
DST = "/tmp/article-copy-v1/medium/article-slug"
BASE = "https://want-mgmt-previews.maxpetrusenko-nextjs.pages.dev/medium/article-slug/"
TITLE_TEXT = "Article Title"
SUBTITLE_TEXT = "Subtitle line."
READ_NEXT_TITLE = "Read Next Article Title"
READ_NEXT_URL = "https://medium.com/@max.petrusenko/read-next-slug"
CANONICAL_URL = "https://www.maxpetrusenko.com/medium/article-slug/"
REMOVE_DIRECT_ANSWER = True

html = open(SRC).read()

# 1. Strip <style> block
html = re.sub(r"<style>.*?</style>", "", html, flags=re.S)

# 2. Dedupe repeated title block: second h1 + subtitle paragraph after it
html = re.sub(
    r'\s*<h1>%s</h1>\s*<p><em>%s</em></p>' % (re.escape(TITLE_TEXT), re.escape(SUBTITLE_TEXT)),
    '', html, count=1)

# 3. Remove "Direct answer:" anti-pattern block (skill: no direct-answer openers)
if REMOVE_DIRECT_ANSWER:
    html = re.sub(r'<p><strong>Direct answer:</strong>.*?</p>\s*', '', html, flags=re.S)

# 4. Strip class/style/loading attributes so Medium gets bare semantic tags
html = re.sub(r'\s+class="[^"]*"', '', html)
html = re.sub(r'\s+style="[^"]*"', '', html)
html = re.sub(r'\s+loading="lazy"', '', html)

# 5. Make image srcs absolute (assumes src="assets/..." relative layout)
html = re.sub(r'src="assets/([^"]+)"', lambda m: f'src="{BASE}assets/{m.group(1)}"', html)

# 6. Clean link attrs
html = re.sub(r'\s+target="_blank"', '', html)
html = re.sub(r'\s+rel="noopener"', '', html)

# 7. Add Select / Copy-as-HTML buttons before the first h1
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
html = html.replace('<body>', '<body>\n' + copy_block, 1)

# 8. Append bio + read next before </body> (NEVER append the "This story
#    originally appears at maxpetrusenko.com" line — Max 2026-08-14: it is
#    unwanted on every article. Canonical is set in the Medium editor panel,
#    not in the body copy.)
bio_block = '''
<hr style="border:0;border-top:1px solid #d8d2c8;margin:48px 0 24px;">
<p><em><a href="http://maxpetrusenko.com/links">Max Petrusenko</a> works remotely in the software development industry and travels the world to stay in touch with the latest trends. His <a href="https://cryptobase.substack.com/">Cryptobase</a> newsletter provides insightful actions that thoughtful people need to take in this fast and chaotic environment. He is also researching topics of spirituality and mysticism and brings them to the mainstream. Join people who follow him on <a href="https://medium.com/@max.petrusenko">Medium</a>, <a href="https://twitter.com/petrusenko_max">Twitter</a>, and <a href="https://cryptobase.substack.com/">Substack</a>.</em></p>
<p><strong>Read next:</strong> <a href="%s">%s</a></p>
''' % (READ_NEXT_URL, READ_NEXT_TITLE)
html = html.replace('</body>', bio_block + '</body>', 1)

os.makedirs(DST, exist_ok=True)
with open(os.path.join(DST, "index.html"), "w") as f:
    f.write(html)

# copy assets dir alongside (adjust src dir per layout)
assets_src = os.path.join(os.path.dirname(SRC), "assets")
if os.path.isdir(assets_src):
    shutil.copytree(assets_src, os.path.join(DST, "assets"), dirs_exist_ok=True)

print("written:", DST)
import collections
tags = re.findall(r"<(h1|h2|p|img|a|em|strong|hr)[ >]", html)
print(collections.Counter(tags))
print("classes:", len(re.findall(r'class="', html)))
