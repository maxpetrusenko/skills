#!/usr/bin/env python3
"""Deterministic checks for a frontend-design HTML page. Usage: validate-frontend.py <file.html>
Exit 0 when every check passes, 1 otherwise. Each failing check prints one FAIL line."""
import colorsys, re, sys

CLICHE = {'inter', 'roboto', 'arial', 'helvetica', 'system-ui', '-apple-system', 'sans-serif', 'space grotesk',
          'segoe ui', 'blinkmacsystemfont', 'ui-sans-serif'}
GENERIC = {'serif', 'monospace', 'sans-serif', 'cursive', 'inherit'}
TIME = r'\d*\.?\d+m?s'
EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF]')


def rgb(h):
    h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def check(raw):
    fails = []
    names = []
    for decl in re.findall(r'(?:font-family|--[\w-]*font[\w-]*)\s*:\s*([^;}]+)', raw, re.I):
        first = decl.split(',')[0].strip().strip('"\'').lower()
        if first and not first.startswith('var('):
            names.append(first)
    if not names or names[0] in CLICHE:
        fails.append('no_cliche_fonts: first declared font is generic or a cliche (Inter, Roboto, Arial, system stacks, Space Grotesk)')
    if len({n for n in names if n not in CLICHE and n not in GENERIC}) < 2:
        fails.append('two_distinct_families: pair a display font with a body font (two non-generic families)')
    if len(re.findall(r'--[\w-]+\s*:', raw)) < 3:
        fails.append('css_vars: define at least three CSS custom properties')
    staggered = (re.search(r'(?:animation|transition)-delay\s*:', raw)
                 or re.search(r'animation\s*:[^;}]*?' + TIME + r'[^;}]*?' + TIME, raw)
                 or re.search(r'--(?:delay|i|index|stagger)(?:-[\w-]+)?\s*:', raw))
    if not staggered:
        fails.append('staggered_delay: add staggered reveals (animation-delay, transition-delay or a delay variable)')
    if not re.search(r'@keyframes|animation\s*:|transition\s*:', raw):
        fails.append('motion: add CSS animation or transition')
    bg = re.search(r'(?:body|html)[^{}]*\{[^}]*background(?:-color)?\s*:\s*([^;}]+)', raw, re.I | re.S)
    if bg and bg.group(1).strip().lower() in ('#fff', '#ffffff', 'white', '#fefefe'):
        fails.append('background: plain white page background')
    for h in re.findall(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b', raw):
        hue, light, sat = colorsys.rgb_to_hls(*rgb(h))
        if 0.70 <= hue <= 0.83 and sat > 0.25 and 0.15 < light < 0.9:
            fails.append(f'no_purple: #{h} is purple'); break
    if EMOJI.search(raw):
        fails.append('no_emoji: use SVG icons, not emoji')
    if re.search(r'<button|role="button"', raw, re.I):
        if not re.search(r'cursor\s*:\s*pointer', raw, re.I):
            fails.append('cursor_pointer: clickable elements need cursor: pointer')
        if ':hover' not in raw:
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
