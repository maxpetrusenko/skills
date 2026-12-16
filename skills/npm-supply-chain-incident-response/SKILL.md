---
name: npm-supply-chain-incident-response
description: "Respond to npm/package-manager supply-chain incidents across Max's repositories: research advisories, inventory affected packages, scan for IOCs, apply safe package-manager mitigations, open PRs, and report residual credential/runner risk."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [security, npm, supply-chain, github, pnpm, incident-response, dependency-audit]
    related_skills: [github-pr-workflow, github-repo-management, local-device-forensics, agent-research-workflows]
---

# npm Supply-Chain Incident Response

Use this when Max points to an npm/package-manager compromise, malicious package advisory, dependency hijack, or install-time malware concern and asks for protection across repos.

## Operating stance

- Move fast, but do not run dependency install scripts unless explicitly needed and safe.
- Separate **repo state** from **host exposure**: clean lockfiles and no IOCs do not prove a developer machine or CI runner never executed malware during the incident window.
- Prefer PRs for hardening changes unless Max explicitly asks for direct pushes/merges.
- Preserve dirty local work. If a local repo is dirty, use a clean temp clone for remediation PRs.

## Workflow

1. **Research authoritative facts**
   - Read the primary advisory, upstream maintainer postmortem, affected package/version list, fixed versions, IOCs, and recommended mitigations.
   - Capture source URLs in the final report.
   - Distinguish affected package families from similarly named but unaffected packages.

2. **Build the affected package/IOC set**
   - Package names and exact bad versions.
   - Malware strings, domains, file names, malicious commit SHAs, install scripts, or fake dependencies.
   - Package-manager-specific mitigations (`pnpm minimum-release-age`, npm/yarn equivalents, lockfile overrides, registry pinning, provenance checks).

3. **Inventory remote repos first**
   - Use GitHub API/tree reads to avoid cloning every repo.
   - Check `package.json`, lockfiles, workspace files, `.npmrc`, and GitHub Actions workflows.
   - Count coverage explicitly: repos listed, default branches readable, Node/package repos, affected-family refs, exact bad versions, IOC hits.

4. **Inventory local repos when host exposure matters**
   - Scan local git repos under the active project roots.
   - Exclude heavy/generated directories (`node_modules`, `.git`, `dist`, `build`, `.next`, `target`, virtualenvs).
   - Report dirty repos separately; do not overwrite their work.

5. **Apply minimal safe mitigation**
   - For pnpm repos exposed to fresh package compromise windows, add repo-level `.npmrc`:

     ```ini
     minimum-release-age=1440
     ```

   - This delays newly published packages by 24 hours and reduces exposure while advisories/yanks propagate.
   - Do not blindly rewrite workflow permissions, OIDC, or `pull_request_target` usage across repos. Flag them for repo-specific review unless the fix is obvious and requested.

6. **Open and verify PRs**
   - Use `github-pr-workflow`.
   - Verify `gh pr diff --name-only` shows only intended files.
   - Verify package-manager config reads the new setting, e.g. `pnpm config get minimum-release-age`.
   - Watch CI or at least record when no checks are configured.

7. **Report residual risk**
   - State whether exact bad versions and IOCs were found.
   - Link PRs and reports.
   - Name remaining manual work: merge PRs, inspect/rotate credentials for any host or runner that installed during the incident window, review risky workflows.

## Reusable commands

Remote repo list:

```bash
gh repo list maxpetrusenko --limit 500 \
  --json nameWithOwner,isPrivate,updatedAt,url,defaultBranchRef
```

Read a default-branch tree:

```bash
gh api repos/<owner/repo>/git/trees/<branch>?recursive=1
```

Fetch a file without cloning:

```bash
gh api repos/<owner/repo>/contents/<path>?ref=<branch> --jq .content | base64 -d
```

IOC scan pattern:

```bash
grep -RIn --exclude-dir=node_modules --exclude-dir=.git \
  -E '<ioc1>|<ioc2>|<malicious_file>\.js' .
```

PR verification:

```bash
gh pr view <PR> --repo <owner/repo> --json url,state,commits,files \
  --jq '{url,state,commits:[.commits[].oid],files:[.files[].path]}'
gh pr diff <PR> --repo <owner/repo> --name-only
```

## Pitfalls

- Do not treat `@tanstack/query`-style packages as affected just because a Router/Start advisory mentions `@tanstack/*`; use the advisory's concrete package list.
- Do not claim host safety from repo scans. Install-time malware may have executed without leaving repo artifacts.
- Do not run `pnpm install` in a potentially affected repo just to inspect metadata. Prefer static lockfile/package scans.
- When using temp clones of forks, check remotes and pass `--repo` to `gh pr create`; otherwise PR creation can target the upstream or fail with confusing base/head errors.
- If branch background automation adds unrelated files, clean the branch before reporting and re-check GitHub's actual PR files.
- For package/skill compromise reports surfaced from social bookmarks, treat the social post as a lead, not proof. Verify against upstream advisories, package registry metadata, maintainer posts, and exact bad versions before changing repos.
- Third-party agent skills and MCP/CLI packs are supply-chain code, not just prompts. Inspect `SKILL.md`, scripts, package manifests, lockfiles, and install instructions before copying them into `~/.hermes/skills` or running `npx skills add`/global installs.
- Watch for terminal copy-paste attacks in install snippets: Unicode homographs, hidden control characters/ANSI injection, line continuations, command substitution, dotfile overwrites, `curl | sh`, and postinstall hooks.

## Fresh incident leads to verify when relevant

- 2026-05 X bookmark batch surfaced reports of npm/agent-tooling compromises: `node-ipc` malicious versions, broader Socket-reported compromised npm artifacts, and a claim of malware in a popular ClawHub skill. Use these as triggers to verify advisories and then run the workflow above; do not execute suspected packages while investigating.
- Defensive default for new Node repos remains repo-level package-manager delay/provenance hardening where practical, plus static lockfile/IOC scans and credential rotation guidance for machines/runners that installed during an affected window.

## Session reference

- TanStack Router/Start incident remediation example: `references/tanstack-router-2026-05.md`
