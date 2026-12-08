#!/usr/bin/env python3
"""Lint skills/: SKILL.md present with name+description, referenced relative paths exist,
no two skill bodies more than 0.95 similar. Usage: scripts/check-skills.py [skills_dir]"""
import os, re, sys, collections

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills')
# Only prose references count: markdown link targets and backticked paths, outside code fences.
# Paths inside fenced blocks are examples about the user's project, not files the skill ships.
LOCAL = r'(?:\./)?((?:references?|scripts|assets|templates|examples|rules|agents)/[\w./-]+\.\w+)'
PATH_RX = re.compile(r'\]\(' + LOCAL + r'\)|`' + LOCAL + r'`')
FENCE_RX = re.compile(r'^(```|~~~).*?^\1', re.S | re.M)
SIM_LIMIT = 0.95
errors = []
notes = []


def frontmatter(txt):
    m = re.match(r'---\s*\n(.*?)\n---', txt, re.S)
    if not m:
        return None
    out, key = {}, None
    for l in m.group(1).split('\n'):
        k = re.match(r'^(name|description):\s*(.*)$', l)
        if k:
            key = k.group(1)
            out[key] = k.group(2).strip().strip('"\'').strip('>|-').strip()
        elif key and l.startswith((' ', '\t')):  # folded or indented continuation
            out[key] = (out[key] + ' ' + l.strip()).strip()
        else:
            key = None
    return out


def shingles(t):
    w = re.findall(r'\w+', t.lower())
    return {' '.join(w[i:i + 4]) for i in range(max(1, len(w) - 3))}


bodies = {}
for name in sorted(os.listdir(ROOT)):
    d = os.path.join(ROOT, name)
    if os.path.islink(d):
        errors.append(f'{name}: symlink in skills/ ({os.readlink(d)}); vendor the files instead')
        continue
    if not os.path.isdir(d):
        continue
    skm = os.path.join(d, 'SKILL.md')
    if not os.path.exists(skm):
        nested = any(f == 'SKILL.md' for _, _, fs in os.walk(d) for f in fs)
        if nested or os.path.exists(os.path.join(d, 'RETAINED.md')):
            continue  # a bundle of nested skills, or code kept on purpose (RETAINED.md explains why)
        errors.append(f'{name}: no SKILL.md (add one, or RETAINED.md if only code is kept)')
        continue
    txt = open(skm, errors='replace').read()
    fm = frontmatter(txt)
    if fm is None:
        errors.append(f'{name}: no frontmatter')
    else:
        raw_fm = re.match(r'---\s*\n(.*?)\n---', txt, re.S).group(1)
        for ln in raw_fm.split('\n'):
            if '\t' in ln[:len(ln) - len(ln.lstrip())]:
                errors.append(f'{name}: tab indentation in frontmatter'); break
        top = [ln for ln in raw_fm.split('\n') if ln.strip() and not ln.startswith((' ', '\t', '#', '-'))]
        badln = [ln for ln in top if not re.match(r'^[A-Za-z_][\w-]*\s*:', ln)]
        if badln:
            errors.append(f'{name}: frontmatter line is not "key: value": {badln[0][:50]!r}')
        at = re.search(r'^allowed-tools[ \t]*:[ \t]*(.*)$', raw_fm, re.M)
        if at:
            if not at.group(1).strip():
                errors.append(f'{name}: allowed-tools must be one comma-separated line (Read, Grep), not a YAML list')
            notes.append(name)
        for k in ('name', 'description'):
            if not fm.get(k):
                errors.append(f'{name}: frontmatter missing {k}')
        nm, desc = fm.get('name', ''), fm.get('description', '')
        if nm and not re.fullmatch(r'[a-z0-9-]{1,64}', nm):
            errors.append(f'{name}: name must be lowercase letters, digits, hyphens, max 64 chars')
        if re.search(r'anthropic|claude', nm):
            errors.append(f'{name}: name contains a reserved word (anthropic, claude)')
        if len(desc) > 1024:
            errors.append(f'{name}: description over 1024 chars ({len(desc)})')
        if re.search(r'</?[a-zA-Z][^>]*>', nm + desc):
            errors.append(f'{name}: XML tag in name or description')
        if fm.get('name') and fm['name'] != name:
            errors.append(f'{name}: frontmatter name {fm["name"]!r} != directory name')
    prose = FENCE_RX.sub('', txt)
    for p in sorted({a or b for a, b in PATH_RX.findall(prose)}):
        if any(c in p for c in '<>*{}$'):
            continue
        full = os.path.join(d, p)
        if not os.path.exists(full):
            errors.append(f'{name}: referenced path missing: {p}')
        elif p.endswith('.sh') and not os.access(full, os.X_OK):
            errors.append(f'{name}: referenced script not executable: {p}')
    # CLAUDE.md rule: data/ holds auth state and is never committed
    for dp, _, fns in os.walk(os.path.join(d, 'data')):
        for fn in fns:
            if re.search(r'auth|token|cookie|session|secret|\.env', fn, re.I):
                errors.append(f'{name}: credential-looking file under data/: {os.path.join(dp, fn)}')
    body = re.sub(r'^---.*?\n---', '', txt, count=1, flags=re.S)
    if len(body) > 400:
        bodies[name] = shingles(body)

idx = collections.defaultdict(list)
for n, s in bodies.items():
    for h in sorted(hash(x) for x in s)[:16]:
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

for e in errors:
    print('FAIL', e)
if notes:
    print(f'NOTE {len(notes)} skill(s) declare allowed-tools; a headless run (claude -p) must allow the Skill tool or they fail to launch (see scripts/smoke-load.py)')
print(f'{len(errors)} problem(s)')
sys.exit(1 if errors else 0)
