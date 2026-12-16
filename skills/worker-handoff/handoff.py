#!/usr/bin/env python3
"""worker-handoff: template, validate, receipt. Stdlib only.

  handoff.py new [slug]        print template (slug fills the title)
  handoff.py validate <file>   exit 1 + reasons on failure
  handoff.py receipt <file>    print receipt (<= 2 KB)
"""
import re
import subprocess
import sys
from pathlib import Path

WARN_BYTES = 2048
HARD_BYTES = 4096
RECEIPT_MAX = 2048

SECTIONS = [  # (key, heading)
    ("task", "Task / goal"),
    ("state", "Current state"),
    ("decisions", "Decisions (with why)"),
    ("files", "Relevant files and paths"),
    ("commits", "Commits / PR / SHA"),
    ("tests", "Tests and results"),
    ("unresolved", "Unresolved"),
    ("next", "Next recommended action"),
]
STATUSES = ("done", "blocked", "context-limit", "turn-limit")

TEMPLATE = """# Handoff: {slug}
Status: done | blocked | context-limit | turn-limit
Repo: <absolute repo or worktree path, or none>
Written: <yyyy-mm-dd hh:mm>

## Task / goal
<what was asked, in 1-3 lines; the success condition>

## Current state
<what exists now; what is finished, half-done, untouched>

## Decisions (with why)
- <decision> - <why; what was rejected>

## Relevant files and paths
- `<path>` - <role / what changed>   (append "(new)" or "(planned)" if absent on disk)

## Commits / PR / SHA
- `<sha>` <subject>   (or: none)
- PR: <#n or url or none>; pushed: yes/no

## Tests and results
- `<command>` -> <pass/fail counts, key output>

## Unresolved
- <open item, blocker, or "none">

## Next recommended action
<one concrete next step for the fresh worker>
"""

PLACEHOLDER = re.compile(r"^\s*<[^>]*>\s*$")
SHA_RE = re.compile(r"\b[0-9a-f]{7,40}\b")


def parse(text):
    """Return {key: body}, plus header dict."""
    heads = {h.lower(): k for k, h in SECTIONS}
    out, cur, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.*?)\s*$", line)
        if m:
            if cur:
                out[cur] = "\n".join(buf).strip()
            cur, buf = heads.get(m.group(1).lower()), []
        elif cur:
            buf.append(line)
    if cur:
        out[cur] = "\n".join(buf).strip()
    return out


def header(text, name):
    m = re.search(rf"^{name}:\s*(.*)$", text, re.M | re.I)
    return m.group(1).strip() if m else ""


def repo_root(path, text):
    r = header(text, "Repo")
    if r and r.lower() != "none" and not r.startswith("<"):
        return Path(r).expanduser()
    p = path.resolve().parent
    if p.name == ".handoffs":
        return p.parent
    return None


def git_ok(repo, sha):
    try:
        return subprocess.run(
            ["git", "-C", str(repo), "cat-file", "-e", f"{sha}^{{commit}}"],
            capture_output=True, timeout=15).returncode == 0
    except Exception:
        return False


def path_tokens(body):
    toks = []
    for line in body.splitlines():
        if re.search(r"\((new|planned|deleted)\)", line, re.I):
            continue
        ticks = re.findall(r"`([^`]+)`", line)
        cands = ticks or re.findall(r"^[-*]\s+(\S+)", line)
        for t in cands:
            if t.startswith("<") or " " in t.strip():
                continue
            if "/" in t or t.startswith(("~", ".")):
                toks.append(t)
    return toks


def validate(path):
    errs, warns = [], []
    p = Path(path)
    if not p.is_file():
        return [f"not a file: {path}"], []
    raw = p.read_bytes()
    text = raw.decode("utf-8", "replace")
    n = len(raw)
    if n > HARD_BYTES:
        errs.append(f"size {n} B exceeds hard limit {HARD_BYTES} B")
    elif n > WARN_BYTES:
        warns.append(f"size {n} B exceeds target {WARN_BYTES} B")
    secs = parse(text)
    for k, h in SECTIONS:
        body = secs.get(k)
        if body is None:
            errs.append(f"missing section: ## {h}")
        elif not body or all(PLACEHOLDER.match(l) or not l.strip() for l in body.splitlines()):
            errs.append(f"empty or placeholder section: ## {h}")
    st = header(text, "Status")
    if st not in STATUSES:
        errs.append(f"Status must be one of {'/'.join(STATUSES)} (got {st!r})")
    root = repo_root(p, text)
    for t in path_tokens(secs.get("files", "")):
        q = Path(t).expanduser()
        if not q.is_absolute():
            q = (root or Path.cwd()) / q
        if not q.exists():
            errs.append(f"path does not exist: {t}")
    shas = SHA_RE.findall(secs.get("commits", ""))
    if shas:
        if root is None or not root.is_dir():
            errs.append("SHAs listed but no usable Repo: header or .handoffs/ parent to resolve them")
        else:
            for s in dict.fromkeys(shas):
                if not git_ok(root, s):
                    errs.append(f"SHA does not resolve in {root}: {s}")
    elif "none" not in secs.get("commits", "").lower() and secs.get("commits"):
        warns.append("Commits section has no SHA and no 'none'")
    return errs, warns


def receipt(path):
    text = Path(path).read_text(errors="replace")
    secs = parse(text)
    title = (re.match(r"# Handoff:\s*(.*)", text) or [None, Path(path).stem])[1]

    def first(k, n):
        b = secs.get(k, "").strip()
        return b[:n] + ("..." if len(b) > n else "")

    out = [
        f"RECEIPT {title}",
        f"Status: {header(text, 'Status')}",
        f"Handoff: {Path(path).resolve()}",
        f"Goal: {first('task', 300)}",
        f"State: {first('state', 400)}",
        f"Commits: {first('commits', 250)}",
        f"Tests: {first('tests', 250)}",
        f"Unresolved: {first('unresolved', 300)}",
        f"Next: {first('next', 250)}",
        "Worker ends here. Read the handoff for detail; do not SendMessage this worker.",
    ]
    s = "\n".join(out)
    b = s.encode()
    if len(b) > RECEIPT_MAX:  # hard cap, keep path line intact via trimming tail of long text
        s = b[: RECEIPT_MAX - 4].decode("utf-8", "ignore") + "..."
    return s


def main(argv):
    if len(argv) < 2 or argv[1] not in ("new", "validate", "receipt"):
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "new":
        print(TEMPLATE.format(slug=argv[2] if len(argv) > 2 else "<slug>"), end="")
        return 0
    if len(argv) < 3:
        print(f"usage: handoff.py {cmd} <file>", file=sys.stderr)
        return 2
    if cmd == "validate":
        errs, warns = validate(argv[2])
        for w in warns:
            print(f"WARN: {w}", file=sys.stderr)
        for e in errs:
            print(f"FAIL: {e}", file=sys.stderr)
        if not errs:
            print("OK")
        return 1 if errs else 0
    print(receipt(argv[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
