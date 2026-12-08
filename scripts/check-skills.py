#!/usr/bin/env python3
"""Lint skills/. Usage: scripts/check-skills.py [skills_dir]

Per skill: SKILL.md with name and description frontmatter (CRLF tolerated), name equals the directory and is
lowercase letters, digits and hyphens (max 64, no reserved words), description max 1024 chars without XML tags,
allowed-tools on one comma-separated line without '#' comments, referenced relative paths exist (prose backticks
and links outside code fences), referenced .sh scripts are executable, no credential-looking files under data/,
no symlinks anywhere, no two skill bodies more than 0.95 similar. A dir without SKILL.md is allowed only as a bundle
of nested skills or with RETAINED.md; nested SKILL.md files get the frontmatter checks.
A SKILL.md that teaches how to write skills may carry <!-- check-skills: example-paths --> to skip the path rule.
"""
import collections, hashlib, os, re, sys

LOCAL = r'(?:\./)?((?:references?|scripts|assets|templates|examples|rules|agents)/[\w./-]+\.\w+)'
PATH_RX = re.compile(r'\]\(' + LOCAL + r'\)|`' + LOCAL + r'`')
FRONT_RX = re.compile(r'\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)', re.S)
EXAMPLE_MARK = '<!-- check-skills: example-paths -->'
SIM_LIMIT = 0.95


def norm(txt):
    return txt.replace('\r\n', '\n').replace('\r', '\n')


def strip_fences(txt):
    """Remove fenced code blocks (``` or ~~~, any length >= 3; a fence closes with the same char and >= length)."""
    out, fence = [], None
    for line in txt.split('\n'):
        m = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
        if fence is None:
            if m:
                fence = m.group(1)
                continue
            out.append(line)
        elif m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and line.strip() == m.group(1):
            fence = None
    return '\n'.join(out)


def frontmatter(txt):
    m = FRONT_RX.match(norm(txt))
    if not m:
        return None
    out, key = {}, None
    for l in m.group(1).split('\n'):
        k = re.match(r'^(name|description):\s*(.*)$', l)
        if k:
            key = k.group(1)
            out[key] = k.group(2).strip().strip('"\'').strip('>|-').strip()
        elif key and l.startswith((' ', '\t')):
            out[key] = (out[key] + ' ' + l.strip()).strip()
        else:
            key = None
    return out


def shingles(t):
    w = re.findall(r'\w+', t.lower())
    return {' '.join(w[i:i + 4]) for i in range(max(1, len(w) - 3))}


def h64(s):
    return hashlib.blake2b(s.encode(), digest_size=8).digest()


def check_frontmatter(label, txt, errors, dirname=None):
    txt = norm(txt)
    fm = frontmatter(txt)
    if fm is None:
        errors.append(f'{label}: no frontmatter')
        return None
    raw_fm = FRONT_RX.match(txt).group(1)
    for ln in raw_fm.split('\n'):
        if '\t' in ln[:len(ln) - len(ln.lstrip())]:
            errors.append(f'{label}: tab indentation in frontmatter'); break
    top = [ln for ln in raw_fm.split('\n') if ln.strip() and not ln.startswith((' ', '\t', '#', '-'))]
    badln = [ln for ln in top if not re.match(r'^[A-Za-z_][\w-]*\s*:', ln)]
    if badln:
        errors.append(f'{label}: frontmatter line is not "key: value": {badln[0][:50]!r}')
    at = re.search(r'^allowed-tools[ \t]*:[ \t]*(.*)$', raw_fm, re.M)
    if at:
        if not at.group(1).strip():
            errors.append(f'{label}: allowed-tools must be one comma-separated line (Read, Grep), not a YAML list')
        elif '#' in at.group(1):
            errors.append(f'{label}: allowed-tools contains "#"; YAML reads it as a comment and drops the rest of the line')
    for k in ('name', 'description'):
        if not fm.get(k):
            errors.append(f'{label}: frontmatter missing {k}')
    nm, desc = fm.get('name', ''), fm.get('description', '')
    if dirname is not None:
        if nm and not re.fullmatch(r'[a-z0-9-]{1,64}', nm):
            errors.append(f'{label}: name must be lowercase letters, digits, hyphens, max 64 chars')
        if re.search(r'anthropic|claude', nm):
            errors.append(f'{label}: name contains a reserved word (anthropic, claude)')
        if nm and nm != dirname:
            errors.append(f'{label}: frontmatter name {nm!r} != directory name')
    if len(desc) > 1024:
        errors.append(f'{label}: description over 1024 chars ({len(desc)})')
    if re.search(r'</?[a-zA-Z][^>]*>', nm + desc):
        errors.append(f'{label}: XML tag in name or description')
    return at


def check_tree(name, d, errors):
    for dp, dns, fns in os.walk(d):
        for e in dns + fns:
            if os.path.islink(os.path.join(dp, e)):
                errors.append(f'{name}: symlink {os.path.relpath(os.path.join(dp, e), d)} ({os.readlink(os.path.join(dp, e))}); vendor the files instead')
    for dp, _, fns in os.walk(os.path.join(d, 'data')):
        for fn in fns:
            if re.search(r'auth|token|cookie|session|secret|\.env', fn, re.I):
                errors.append(f'{name}: credential-looking file under data/: {os.path.join(dp, fn)}')


def check(root):
    errors, notes, bodies = [], [], {}
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if os.path.islink(d):
            errors.append(f'{name}: symlink in skills/ ({os.readlink(d)}); vendor the files instead')
            continue
        if not os.path.isdir(d):
            continue
        check_tree(name, d, errors)
        skm = os.path.join(d, 'SKILL.md')
        if not os.path.exists(skm):
            nested = [os.path.join(dp, 'SKILL.md') for dp, _, fs in os.walk(d) if 'SKILL.md' in fs]
            for n in nested:
                check_frontmatter(f'{name}/{os.path.relpath(os.path.dirname(n), d)}', open(n, errors='replace').read(), errors)
            if not nested and not os.path.exists(os.path.join(d, 'RETAINED.md')):
                errors.append(f'{name}: no SKILL.md (add one, or RETAINED.md if only code is kept)')
            continue
        txt = norm(open(skm, errors='replace').read())
        at = check_frontmatter(name, txt, errors, dirname=name)
        if at:
            notes.append(name)
        if EXAMPLE_MARK not in txt:
            prose = strip_fences(txt)
            for p in sorted({a or b for a, b in PATH_RX.findall(prose)}):
                if any(c in p for c in '<>*{}$'):
                    continue
                full = os.path.join(d, p)
                if not os.path.exists(full):
                    errors.append(f'{name}: referenced path missing: {p}')
                elif p.endswith('.sh') and not os.access(full, os.X_OK):
                    errors.append(f'{name}: referenced script not executable: {p}')
        body = FRONT_RX.sub('', txt, count=1)
        if len(body) > 400:
            bodies[name] = shingles(body)
    idx = collections.defaultdict(list)
    for n, s in bodies.items():
        for h in sorted(h64(x) for x in s)[:16]:
            idx[h].append(n)
    seen = set()
    for ns in idx.values():
        if len(ns) > 60:
            continue
        for i in range(len(ns)):
            for j in range(i + 1, len(ns)):
                pr = (ns[i], ns[j])
                if pr in seen:
                    continue
                seen.add(pr)
                a, b = bodies[pr[0]], bodies[pr[1]]
                sim = len(a & b) / len(a | b)
                if sim > SIM_LIMIT:
                    errors.append(f'{pr[0]} ~ {pr[1]}: bodies {sim:.2f} similar')
    return sorted(errors), notes


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills')
    errors, notes = check(root)
    for e in errors:
        print('FAIL', e)
    if notes:
        print(f'NOTE {len(notes)} skill(s) declare allowed-tools; a headless run (claude -p) must allow the Skill tool or they fail to launch (see scripts/smoke-load.py)')
    print(f'{len(errors)} problem(s)')
    sys.exit(1 if errors else 0)
