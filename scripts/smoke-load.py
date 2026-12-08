#!/usr/bin/env python3
"""Does every skill load in a headless Claude Code session? Not for CI: it calls `claude -p`.
Run on the mini via ~/agent-text-audit/queue.sh, never on pro.

  scripts/smoke-load.py                 list check: all repo skills appear in the init event
  scripts/smoke-load.py --invoke NAME   also invoke NAME with the Skill tool allowed; its body must be injected
"""
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = ['--model', 'sonnet', '--output-format', 'stream-json', '--verbose', '--setting-sources', 'project,local']


def events(text):
    for line in text.splitlines():
        try:
            yield json.loads(line)
        except ValueError:
            pass


def init_skills(text):
    for o in events(text):
        if o.get('type') == 'system' and o.get('subtype') == 'init':
            return list(o.get('skills') or [])
    return None


def skill_outcome(text, name):
    """Returns 'loaded', 'error' (Skill tool returned is_error) or 'not-called'."""
    calls = {}
    result = 'not-called'
    for o in events(text):
        c = (o.get('message') or {}).get('content')
        if not isinstance(c, list):
            continue
        for b in c:
            if b.get('type') == 'tool_use' and b.get('name') == 'Skill' and (b.get('input') or {}).get('skill') == name:
                calls[b['id']] = True
            if b.get('type') == 'tool_result' and b.get('tool_use_id') in calls:
                result = 'error' if b.get('is_error') else 'loaded'
    return result


def hidden(name):
    """user-invocable: false skills are not listed in the init event by design."""
    head = open(os.path.join(ROOT, 'skills', name, 'SKILL.md'), errors='replace').read(2000)
    return bool(re.search(r'^user-invocable\s*:\s*false\s*$', head, re.M))


def run(args, cwd, prompt):
    p = subprocess.run(['claude', '-p', prompt] + BASE + args, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600)
    return p.stdout


def main():
    invoke = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--invoke']
    all_names = sorted(d for d in os.listdir(os.path.join(ROOT, 'skills')) if os.path.isfile(os.path.join(ROOT, 'skills', d, 'SKILL.md')))
    names = [n for n in all_names if not hidden(n)]
    tmp = tempfile.mkdtemp(prefix='smoke-load-')
    try:
        dst = os.path.join(tmp, '.claude', 'skills')
        os.makedirs(dst)
        for n in all_names:
            shutil.copytree(os.path.join(ROOT, 'skills', n), os.path.join(dst, n))
        fails = []
        got = init_skills(run(['--max-turns', '1'], tmp, 'Reply with the word ok.'))
        if got is None:
            fails.append('no init event')
        else:
            missing = [n for n in names if n not in got]
            fails += [f'not listed in init: {n}' for n in missing]
            print(f'{len(names) - len(missing)}/{len(names)} skills listed ({len(all_names) - len(names)} user-invocable:false skills excluded)')
        for n in invoke:
            out = run(['--max-turns', '3', '--permission-mode', 'acceptEdits', '--allowedTools', 'Skill', 'Read'], tmp, f'Use the {n} skill on this text: "It is a testament to the vibrant tapestry of the city." Keep the reply short.')
            r = skill_outcome(out, n)
            print(f'{n}: {r}')
            if r != 'loaded':
                fails.append(f'{n}: Skill tool outcome {r}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for f in fails:
        print('FAIL', f)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
