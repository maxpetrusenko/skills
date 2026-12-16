# TanStack Router/Start supply-chain remediation example — May 2026

This is a compact reference from a session responding to the TanStack Router/Start npm compromise.

## Incident facts captured

- Primary advisory: `https://github.com/TanStack/router/security/advisories/GHSA-g7cv-rxg3-hmpx`
- CVE: `CVE-2026-45321`
- Severity: Critical / CVSS 9.6
- Affected family: TanStack Router/Start-related packages, not every `@tanstack/*` package.
- Payload IOCs:
  - `@tanstack/setup`
  - `github:tanstack/router#79ac49eedf774dd4b0cfa308722bc463cfe5885c`
  - `router_init.js`
  - `tanstack_runner.js`

## Useful approach

1. Build explicit sets for affected package names, exact bad versions, and IOCs from the advisory.
2. Use `gh api` remote tree/content reads to scan all accessible repos without cloning everything.
3. Scan `package.json`, lockfiles, `.npmrc`, workspace files, and workflow YAML.
4. Do a separate local scan for local dirty repos and possible host exposure clues.
5. For affected pnpm repos, add repo-level `.npmrc` with `minimum-release-age=1440`.
6. Open PRs rather than mutating dirty working copies.
7. Verify PR diff files and config reading before reporting.

## Commands that worked well

Remote inventory base:

```bash
gh repo list maxpetrusenko --limit 500 \
  --json nameWithOwner,isPrivate,updatedAt,url,defaultBranchRef

gh api repos/<owner/repo>/git/trees/<branch>?recursive=1

gh api repos/<owner/repo>/contents/<path>?ref=<branch> --jq .content | base64 -d
```

IOC scan:

```bash
grep -RIn --exclude-dir=node_modules --exclude-dir=.git \
  -E '@tanstack/setup|79ac49eedf774dd4b0cfa308722bc463cfe5885c|router_init\.js|tanstack_runner\.js' .
```

pnpm mitigation verification:

```bash
pnpm config get minimum-release-age
# expected: 1440
```

PR hygiene:

```bash
gh pr view <PR> --repo <owner/repo> --json url,state,headRefName,baseRefName,commits,files \
  --jq '{url,state,head:.headRefName,base:.baseRefName,commits:[.commits[].oid],files:[.files[].path]}'

gh pr diff <PR> --repo <owner/repo> --name-only
```

## Pitfalls observed

- `gh repo clone` of forks may configure `upstream` in addition to `origin`; PR creation can fail or target the wrong repo unless `--repo <owner/repo>` is explicit.
- Background automation can add unrelated commits/files to a branch. Verify GitHub's PR files, not only local `git diff`.
- Force-pushing away an accidental commit can make a push-triggered Action fail in shallow checkout with `fatal: bad object <GITHUB_BEFORE_SHA>`. If branch diff is clean, an empty retrigger commit can produce a valid green run.
- Clean repo state does not prove no host/runner exposure. If installs happened during the compromise window, recommend host triage and credential rotation.

## Example outcome shape

- Report counts: total repos scanned, Node repos, affected-family refs, exact bad versions, IOC hits.
- PRs opened only for repos with affected-family dependencies.
- Residual workflow risks flagged separately: `pull_request_target`, cache poisoning surfaces, release OIDC, privileged automation.
