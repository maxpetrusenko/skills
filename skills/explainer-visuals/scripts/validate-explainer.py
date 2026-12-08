#!/usr/bin/env python3
"""Deterministic checks for an explainer HTML file. Usage: validate-explainer.py <file.html>
Exit 0 when every check passes, 1 otherwise. Each failing check prints one FAIL line."""
import colorsys, re, sys
from html.parser import HTMLParser

EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿]')
GENERIC = {'arial', 'helvetica', 'sans-serif', 'system-ui', 'serif', 'monospace', '-apple-system',
           'blinkmacsystemfont', 'segoe ui', 'times new roman', 'ui-sans-serif', 'inherit'}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ('style', 'script'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('style', 'script') and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.text.append(data.strip())


def rgb(css):
    h = css.lstrip('#')
    h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def check(raw):
    page = Page()
    page.feed(raw)
    fails = []
    m = re.search(r'<h[12][^>]*>(.*?)</h[12]>', raw, re.S | re.I)
    head = re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''
    if not head or len(head.split()) >= 9:
        fails.append('headline: need an h1/h2 under nine words')
    if not any(re.match(r'^[A-Za-z0-9][A-Za-z0-9 &-]* / [A-Za-z0-9 &-]+$', t) for t in page.text):
        fails.append('eyebrow: need a line shaped like "PROJECT / KIND"')
    # light theme: body/html/:root background must be light (default white passes)
    bg = re.search(r'(?:body|html|:root)[^{}]*\{[^}]*background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6}|white|black)', raw, re.S | re.I)
    if bg:
        c = bg.group(1).lower()
        if c == 'black':
            dark = True
        elif c == 'white':
            dark = False
        else:
            r, g, b = rgb(c)
            dark = (0.2126 * r + 0.7152 * g + 0.0722 * b) <= 0.8
        if dark:
            fails.append('light_theme: page background is dark; use a light theme')
    fams = [f.strip().strip('"\'').lower() for fs in re.findall(r'font-family\s*:\s*([^;}]+)', raw, re.I) for f in fs.split(',') if f.strip()]
    if not any(f not in GENERIC for f in fams):
        fails.append('named_typeface: declare a real typeface (not only system or generic stacks)')
    for h in re.findall(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b', raw):
        hue, light, sat = colorsys.rgb_to_hls(*rgb(h))
        if 0.70 <= hue <= 0.83 and sat > 0.25 and 0.15 < light < 0.9:
            fails.append(f'no_purple: #{h} is purple'); break
    if EMOJI.search(raw):
        fails.append('no_emoji: remove emoji')
    if re.search('[\u2013\u2014]', ' '.join(page.text)):
        fails.append('no_dashes: no en or em dashes in on-screen copy')
    if 'width=device-width' not in raw:
        fails.append('viewport: add <meta name="viewport" content="width=device-width, initial-scale=1">')
    if 'illustrative' in ' '.join(page.text).lower() and 'ILLUSTRATIVE DATA' not in ' '.join(page.text):
        fails.append('illustrative: eyebrow must read "... / ILLUSTRATIVE DATA" when data is illustrative')
    return fails


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: validate-explainer.py <file.html>')
    fails = check(open(sys.argv[1], errors='replace').read())
    for f in fails:
        print('FAIL', f)
    print(f'{len(fails)} problem(s)')
    sys.exit(1 if fails else 0)
