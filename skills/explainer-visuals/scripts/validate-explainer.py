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


# --- CSS helpers (self-contained copy; keep identical in both validators) ---
STYLE_RX = re.compile(r'<style[^>]*>(.*?)</style>', re.S | re.I)
ATTR_RX = re.compile(r'\bstyle\s*=\s*("([^"]*)"|\'([^\']*)\')', re.I)
HEX_RX = re.compile(r'(?<![\w&#])#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')


def css_of(raw):
    """Only CSS: <style> blocks and style="" attributes. Prose, hrefs and ids are not colors."""
    parts = STYLE_RX.findall(raw) + [a or b for _, a, b in ATTR_RX.findall(raw)]
    return '\n'.join(parts)


def custom_props(css):
    props = {}
    for k, v in re.findall(r'(--[\w-]+)\s*:\s*([^;}]+)', css):
        props[k] = v.strip()
    return props


def resolve(value, props, depth=0):
    """Replace var(--x[, fallback]) with its value."""
    def sub(m):
        name, fb = m.group(1), (m.group(2) or '').strip()
        v = props.get(name, fb)
        return resolve(v, props, depth + 1) if depth < 6 else v
    return re.sub(r'var\(\s*(--[\w-]+)\s*(?:,\s*([^)]*))?\)', sub, value)


def parse_color(token):
    """Returns (r, g, b) in 0..1 or None."""
    token = token.strip().lower()
    m = re.fullmatch(r'#([0-9a-f]{6}|[0-9a-f]{3})', token)
    if m:
        h = m.group(1)
        h = ''.join(c * 2 for c in h) if len(h) == 3 else h
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    m = re.match(r'rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)', token)
    if m:
        return tuple(min(int(x), 255) / 255 for x in m.groups())
    return {'white': (1, 1, 1), 'black': (0, 0, 0)}.get(token)


def page_background(css, props):
    """First colour of the last background/background-color declaration on body, html or :root, or None."""
    found = None
    for sel, body in re.findall(r'([^{}]+)\{([^{}]*)\}', css):
        if not re.search(r'(^|[\s,])(body|html|:root)\s*($|,)', sel.strip() + ' '):
            continue
        for val in re.findall(r'background(?:-color)?\s*:\s*([^;}]+)', body):
            val = resolve(val, props)
            m = re.search(r'#[0-9a-fA-F]{3,6}\b|rgba?\([^)]*\)|\b(?:white|black)\b', val)
            if m:
                c = parse_color(m.group(0))
                if c:
                    found = c
    return found


def luminance(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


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
    css = css_of(raw)
    props = custom_props(css)
    bg = page_background(css, props)
    if bg is not None and luminance(bg) <= 0.8:
        fails.append('light_theme: page background is dark; use a light theme')
    fams = []
    for decl in re.findall(r'font-family\s*:\s*([^;}]+)', css, re.I):
        for f in resolve(decl, props).split(','):
            f = f.strip().strip('"\'').lower()
            if f and not f.startswith('var('):
                fams.append(f)
    if not any(f not in GENERIC for f in fams):
        fails.append('named_typeface: declare a real typeface (not only system or generic stacks)')
    for h in HEX_RX.findall(css):
        c = parse_color(h)
        hue, light, sat = colorsys.rgb_to_hls(*c)
        if 0.70 <= hue <= 0.83 and sat > 0.25 and 0.15 < light < 0.9:
            fails.append(f'no_purple: {h} is purple'); break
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
