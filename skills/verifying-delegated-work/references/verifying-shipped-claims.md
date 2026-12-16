# Verifying another agent's shipped-report — command battery

Distilled commands for scoring a claim set (merged / tested / live / measured). Every figure you
quote comes from your own run, not from the report's prose. Nothing here needs write access to the
repo under test: detached worktrees and `git show` keep the shared checkout untouched.

## 1. Which repo, which commit, really merged

```bash
# find which checkout owns the SHAs the report quotes
for d in */; do [ -d "$d/.git" ] && for sha in <sha1> <sha2>; do
  git -C "$d" rev-parse --verify -q "$sha^{commit}" >/dev/null && echo "MATCH $sha $d"; done; done

cd <repo> && git fetch -q origin
git merge-base --is-ancestor <sha> origin/main && echo "ancestor of main"
git rev-list --left-right --count origin/main...<branch>   # how far apart, which side
git log --oneline -1 origin/main                            # has main moved past the claim?
```

Read the artifact without touching the worktree:

```bash
git show origin/main:<path> | grep -n '<marker>'      # the shipped version of a file
git show origin/main:<path> | head -60                # what the review is actually about
```

A shared checkout that is far behind will show the OLD code and read as "the fix is missing".
Always answer "is it in main" from `origin/main`, and say which ref you read.

## 2. Numbers: recompute from the artifact

```bash
# "N of M carry artwork": file presence per catalog entry
python3 - <<'PY'
import json, subprocess
cat = json.loads(subprocess.run(["git","show","origin/main:<catalog.json>"],capture_output=True,text=True).stdout)
files = set(l.split()[0] for l in subprocess.run(["git","ls-tree","-r","origin/main","<dir>"],capture_output=True,text=True).stdout.splitlines() if False)
# simpler: ls-tree gives "<mode> blob <sha>\t<path>"
names = {l.split("\t",1)[1] for l in subprocess.run(["git","ls-tree","-r","origin/main","<dir>"],capture_output=True,text=True).stdout.splitlines()}
print("tracked files:", len(names))
PY

# distinct images behind N files, and how heavily reused
git ls-tree -r origin/main <dir> | awk '{print $3}' | sort | uniq -c | sort -rn | head
# distinct wrappers (programs/collections) from the catalog, to test the report's EXPLANATION
python3 -c "import json,subprocess,collections;
c=json.loads(subprocess.run(['git','show','origin/main:<catalog.json>'],capture_output=True,text=True).stdout);
print(collections.Counter(e['module'] for e in c).most_common(5))"
```

A coincidence between two independently derived counts (distinct blobs == distinct parents) is what
makes a causal claim checkable: it separates "shared by design" from "broken mapping".

## 3. The cited example, hash-tied

```bash
# the four files the report says share one image: do they?
git ls-tree -r origin/main <dir> | awk '$4 ~ /<slug>/' | awk '{print $3, $4}'
```

One blob sha on several rows confirms the cited mechanism (and the reverse — the lesson said to have
no artwork — is just its absence). Cheapest falsifiable claim in any report.

## 4. The claimed test totals, at the claimed commit

```bash
WT=/tmp/verify-$(git rev-parse --short <sha>)
git worktree add --detach "$WT" <sha>
ln -s "$PWD/node_modules" "$WT/node_modules"      # real dirs where the runner needs them
for f in .env .env.local .env.test; do [ -f "$f" ] && cp "$f" "$WT/"; done
cd "$WT" && (npm test > /tmp/test-<sha>.log 2>&1; echo "exit=$?") ; tail -12 /tmp/test-<sha>.log
# typecheck/lint belong INSIDE the app dir that owns the tsconfig
npm run typecheck && npm run lint
cd - && git worktree remove --force "$WT"
```

Quote the runner's own `pass / fail / skipped` and its exit code. A near-match to the report is not a
match; a lower TOTAL on a clean worktree versus a dirty shared tree is expected (cf. rule 9) — compare
the failing set, not the count.

## 5. Liveness from the served bytes

```bash
# locate the chunk inside the running build, then fetch the SAME bytes the browser gets
CH=$(ssh <host> "docker exec <container> grep -rl '<class-or-marker>' /app/.next | head -3")
# map container path -> public URL (Next.js): /app/.next/static/chunks/X.js -> https://<host>/_next/static/chunks/X.js
curl -s --max-time 30 "https://<host>/_next/static/chunks/<X>.js" -o /tmp/live.js -w 'http=%{http_code} bytes=%{size_download}\n'
grep -o '<new-value>' /tmp/live.js | head -2      # want >= 1
grep -c '<old-value>'  /tmp/live.js               # want 0
```

Grep BOTH directions in the one file: a build can carry a superseded rule and its replacement
simultaneously, and only one of them wins at render time. A 200 on the container path is not proof of
what the browser downloads; the public URL is.

## 6. Re-measuring a "we measured it on <third-party site>" figure

```bash
browser-use --session ref open "<page on the reference product>"
browser-use --session ref eval "(() => {const els=[...document.querySelectorAll('<item selector>')];
  const r=els[0].getBoundingClientRect(); const cs=getComputedStyle(els[0]);
  return JSON.stringify({count:els.length,w:r.width,h:r.height,cssW:cs.width,cssH:cs.height});})()"
browser-use --session ref close
```

Report your measurement alongside the reported one, and state which selector produced it. Two
independent instruments agreeing is what makes a borrowed design constant publishable; the report's
"two runs agreed" alone is process you cannot audit.

## 7. Open items and capacity claims

```bash
# where did the two hours actually go? queue = job.startedAt - run.createdAt
RID=$(gh run list --branch <branch> --workflow=<file>.yml --limit 1 --json databaseId -q '.[0].databaseId')
gh run view "$RID" --json createdAt,updatedAt,jobs \
  -q '.jobs[] | "\(.name) \(.conclusion) started=\(.startedAt)"'

# is the pool still saturated, and how many slots are there?
gh api repos/<owner>/<repo>/actions/runners --paginate \
  -q '.runners[] | "\(.name) status=\(.status) busy=\(.busy) labels=\([.labels[].name]|join(","))"'
gh run list --status in_progress --json databaseId,name,createdAt
```

A job whose `startedAt` sits far after the run's `createdAt` is the queue time, and that number is the
capacity cost to name. When every runner is idle and nothing is queued or in progress, the report's
"still holding a builder" is STALE — say so instead of forwarding it as a blocker.

## 8. Permission and access claims

```bash
ssh <host> 'id; groups'                       # as the user the report says failed
ssh <host> 'ls -l <resource>'                 # mode + owning group, e.g. root:docker 660
ssh <host> 'sudo <same command>'              # take a route that works rather than stopping
```

Reproduce the reported failure at the privilege it describes, then verify by a route that does work
(the host's own registry, the container runtime via sudo, the app's status endpoint) instead of
relaying the block as the verdict.

## 9. Output shape

Lead with the verdict, then three buckets, each number carrying its command:

- **verified** — exact match, with the count or hash and how you derived it
- **not verifiable** — process claims ("two independent runs", reviewer taste) that cannot be audited;
  say the number stands and the provenance does not
- **stale** — items that were true when written and are no longer true, named as resolved

Where the report's total for one thing and your total disagree, explain the rule that produced the
delta (cf. rule 35) rather than averaging the two.
