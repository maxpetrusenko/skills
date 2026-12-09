#!/usr/bin/env python3
"""Deterministic layout checks for a Claude Code plugin dir. Usage: validate-plugin.py <plugin-dir>
Exit 0 when every check passes, 1 otherwise."""
import json, os, sys

STANDARD = {'commands': 'commands', 'agents': 'agents', 'skills': 'skills', 'hooks': 'hooks'}


def check(root):
    fails = []
    meta = os.path.join(root, '.claude-plugin')
    manifest = os.path.join(meta, 'plugin.json')
    data = {}
    if not os.path.isfile(manifest):
        fails.append('manifest: .claude-plugin/plugin.json is required')
    else:
        try:
            data = json.load(open(manifest))
        except ValueError as e:
            fails.append(f'manifest: plugin.json is not valid JSON ({e})')
        if isinstance(data, dict) and not data.get('name'):
            fails.append('manifest: plugin.json needs a name')
    if os.path.isdir(meta):
        for entry in sorted(os.listdir(meta)):
            if entry in STANDARD:
                fails.append(f'layout: {entry}/ inside .claude-plugin/; components belong at the plugin root')
    if isinstance(data, dict):
        for field, std in STANDARD.items():
            v = data.get(field)
            if isinstance(v, str) and v.strip('./') == std:
                fails.append(f'standard path: do not set "{field}" to its standard path {v!r}')
    return fails


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: validate-plugin.py <plugin-dir>')
    fails = check(sys.argv[1])
    for f in fails:
        print('FAIL', f)
    print(f'{len(fails)} problem(s)')
    sys.exit(1 if fails else 0)
