# X post linked-repo local install audit

Use when Max gives an X post that lists tools/repos and asks variants of “what was installed/used from this?”

## Proven read-only workflow

1. Read the post/thread without posting.
   - Prefer `bird --chrome-profile 'Profile 2' thread '<x-url>' --json` for extraction.
   - Preserve the raw JSON in `/tmp` if follow-up parsing may be needed.
2. Resolve all `t.co` links from the post text.
   - `curl -k -sIL -A 'Mozilla/5.0' '<t.co-url>'` and read `location:` headers.
   - Python `urllib` can fail on local cert verification; curl with `-k` was the reliable fallback here.
3. Build the repo/tool list from resolved URLs. Do not assume the post text’s numbering or labels are accurate.
4. Check local state in three buckets:
   - active/global commands: `command -v <tool>`, `<tool> --version` where safe
   - cloned/reference repos: search known state/project roots, especially `~/.hermes/state/`, `~/.hermes/`, `~/Desktop/Projects/`
   - install artifacts: `node_modules`, `.venv`, `venv`, `dist`, `build`, lockfiles, `pyproject.toml`, `package.json`, `Makefile`, `install.sh`
5. Distinguish clearly between:
   - installed and active
   - cloned/read as reference only
   - analyzed in a prior session/report
   - not present / not on PATH
6. Search prior sessions/reports when a local sandbox or report already exists. Prefer using the prior report rather than redoing expensive repo review.
7. Final answer should be terse and evidence-backed: resolved list, what is active, what was only cloned/read, where the sandbox/report lives, and the bottom line.

## Useful commands

```bash
bird --chrome-profile 'Profile 2' thread '<x-url>' --json > /tmp/thread.json
python3 - <<'PY'
import json, re
text=json.load(open('/tmp/thread.json'))[0]['text']
print('\n'.join(re.findall(r'https://t\.co/\w+', text)))
PY

for u in $(python3 - <<'PY'
import json, re
text=json.load(open('/tmp/thread.json'))[0]['text']
print('\n'.join(re.findall(r'https://t\.co/\w+', text)))
PY
); do
  echo "--- $u"
  curl -k -sIL -A 'Mozilla/5.0' "$u" | awk 'tolower($0) ~ /^location:|^http\//'
done
```

## Pitfalls

- `search_files` over `/Users/maxsmacmini` can time out. Use bounded roots and prune `.git`, `node_modules`, `.venv`, cache dirs.
- Do not treat a cloned repo under `~/.hermes/state/.../repos/` as installed; it may just be a read-only review artifact.
- Do not read or dump credential files while checking install state.
- If the X post links to Hermes Agent or Hermes tooling, load `hermes-agent` before advising on configuration/install changes; for read-only audit, direct command/version checks are enough.
