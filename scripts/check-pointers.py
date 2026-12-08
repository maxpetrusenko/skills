#!/usr/bin/env python3
"""Pointer skills replace a rule list with a pointer to an official lint config. This check keeps the pointer honest.

For each skill in POINTER_SKILLS: the SKILL.md frontmatter has `lint-targets` (comma-separated npm package names),
every target is named in the body, and with --online every target exists on the npm registry.
A network error is a warning, a 404 is a failure.
Usage: check-pointers.py [--online] [skills_dir]"""
import os, re, sys, urllib.error, urllib.request

POINTER_SKILLS = ['nestjs-best-practices', 'vercel-react-best-practices', 'react-native-best-practices',
                  'vercel-react-native-skills', 'vue-best-practices']


def targets(txt):
    m = re.match(r'---\s*\n(.*?)\n---\s*\n(.*)', txt, re.S)
    if not m:
        return None, txt
    k = re.search(r'^lint-targets[ \t]*:[ \t]*(.+)$', m.group(1), re.M)
    return ([t.strip() for t in k.group(1).split(',') if t.strip()] if k else None), m.group(2)


def exists_on_npm(pkg, fetch=None):
    """True/False, or None on a network error."""
    url = 'https://registry.npmjs.org/' + pkg.replace('/', '%2f')
    try:
        (fetch or (lambda u: urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=15).status))(url)
        return True
    except urllib.error.HTTPError as e:
        return False if e.code == 404 else None
    except Exception:
        return None


def check(root, online=False, fetch=None):
    fails, warns = [], []
    for name in POINTER_SKILLS:
        p = os.path.join(root, name, 'SKILL.md')
        if not os.path.exists(p):
            fails.append(f'{name}: SKILL.md missing'); continue
        tg, body = targets(open(p, errors='replace').read())
        if not tg:
            fails.append(f'{name}: frontmatter lint-targets missing'); continue
        for t in tg:
            if t not in body:
                fails.append(f'{name}: lint target {t!r} is not named in the body')
            elif online:
                r = exists_on_npm(t, fetch)
                if r is False:
                    fails.append(f'{name}: lint target {t!r} not found on npm')
                elif r is None:
                    warns.append(f'{name}: could not reach npm for {t!r}')
    return fails, warns


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--online']
    root = args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills')
    fails, warns = check(root, '--online' in sys.argv)
    for w in warns:
        print('WARN', w)
    for f in fails:
        print('FAIL', f)
    print(f'{len(fails)} problem(s)')
    sys.exit(1 if fails else 0)
