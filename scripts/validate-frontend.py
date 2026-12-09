#!/usr/bin/env python3
"""Deterministic checks for a frontend-design HTML page. Usage: validate-frontend.py <file.html>
Exit 0 when every check passes, 1 otherwise. Each failing check prints one FAIL line."""
import colorsys, re, sys

CLICHE = {'inter', 'roboto', 'arial', 'helvetica', 'system-ui', '-apple-system', 'sans-serif', 'space grotesk',
          'segoe ui', 'blinkmacsystemfont', 'ui-sans-serif'}
GENERIC = {'serif', 'monospace', 'sans-serif', 'cursive', 'inherit'}
TIME = r'\d*\.?\d+m?s'
EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF]')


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
    fails = []
    css = css_of(raw)
    props = custom_props(css)
    names = []
    for decl in re.findall(r'font-family\s*:\s*([^;}]+)', css, re.I):
        first = [f.strip().strip('"\'').lower() for f in resolve(decl, props).split(',')]
        first = [f for f in first if f and not f.startswith('var(')]
        if first:
            names.append(first[0])
    for k, v in props.items():
        if 'font' in k:
            f = resolve(v, props).split(',')[0].strip().strip('"\'').lower()
            if f and not f.startswith('var('):
                names.append(f)
    if not names or names[0] in CLICHE:
        fails.append('no_cliche_fonts: first declared font is generic or a cliche (Inter, Roboto, Arial, system stacks, Space Grotesk)')
    if len({n for n in names if n not in CLICHE and n not in GENERIC}) < 2:
        fails.append('two_distinct_families: pair a display font with a body font (two non-generic families)')
    if len(props) < 3:
        fails.append('css_vars: define at least three CSS custom properties')
    staggered = (re.search(r'(?:animation|transition)-delay\s*:', css)
                 or re.search(r'animation\s*:[^;}]*?' + TIME + r'[^;}]*?' + TIME, css)
                 or any(re.fullmatch(r'--(?:delay|i|index|stagger)(?:-[\w-]+)?', k) for k in props))
    if not staggered:
        fails.append('staggered_delay: add staggered reveals (animation-delay, transition-delay or a delay variable)')
    if not re.search(r'@keyframes|animation\s*:|transition\s*:', css):
        fails.append('motion: add CSS animation or transition')
    bg = page_background(css, props)
    if bg is not None and min(bg) >= 254 / 255:
        fails.append('background: plain white page background')
    for h in HEX_RX.findall(css):
        hue, light, sat = colorsys.rgb_to_hls(*parse_color(h))
        if 0.70 <= hue <= 0.83 and sat > 0.25 and 0.15 < light < 0.9:
            fails.append(f'no_purple: {h} is purple'); break
    if EMOJI.search(raw):
        fails.append('no_emoji: use SVG icons, not emoji')
    if re.search(r'<button|role="button"', raw, re.I):
        if not re.search(r'cursor\s*:\s*pointer', css, re.I):
            fails.append('cursor_pointer: clickable elements need cursor: pointer')
        if ':hover' not in css:
            fails.append('hover_feedback: interactive elements need a :hover state')
    if 'width=device-width' not in raw:
        fails.append('viewport: add a viewport meta tag')
    return fails


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: validate-frontend.py <file.html>')
    fails = check(open(sys.argv[1], errors='replace').read())
    for f in fails:
        print('FAIL', f)
    print(f'{len(fails)} problem(s)')
    sys.exit(1 if fails else 0)
