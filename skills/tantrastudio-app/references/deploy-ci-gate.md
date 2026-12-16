# Deploy gate & CI dispatch

The repo deploys through two GitHub Actions workflows on the single `main` branch,
and they trigger on different path sets.

## Which workflow fires on a push

- `fast-coolify-deploy.yml` deploys the app (Coolify on Contabo) and ONLY triggers
  on: `server.js`, `src/**`, `app/**`, `data/**`, `package.json`, `pnpm-lock.yaml`,
  `pnpm-workspace.yaml`, `Dockerfile`, or that workflow file itself. It does NOT
  trigger on `tests/**` or `site/**`.
- `publish-site.yml` deploys the static marketing site (Cloudflare Pages) and only
  triggers on the marketing site and its tooling. An app commit never touches the
  marketing site and vice versa.

So a chat fix in `src/**` auto-deploys, but a pure test fix in `tests/**` does NOT
re-trigger. After a push that only touches `tests/**` or `site/**`, dispatch a deploy
against current `main` with:

```sh
gh workflow run fast-coolify-deploy.yml
```

`workflow_dispatch` runs against `HEAD` (which includes the just-pushed commits),
so it is the correct way to re-run the gate with a fixture/test fix present.

## Surgical commits

When the working tree also has uncommitted work from other lanes (common on this
repo), stage only the files you changed: `git add <file1> <file2>`, never `git add -A`.
This keeps a client-production commit from sweeping unrelated in-flight work into the
app deploy.

## Reading a red gate

The gate runs, in order: unit, typecheck, lint, e2e, browser, then deploy. Each step
fails independently. When one fails, attribute the flagged file BEFORE deciding it is
your change:

1. `gh run view --job=<id> --log-failed` to get the exact spec/test that failed.
2. Check whether that file is locally modified or untracked (`git status`). If it IS,
   the failure is usually a separate in-flight lane's stale fixture/test, not your
   change — the lane owner has an uncommitted fix.
3. The effective gate is the COMMITTED state, not the dirty working tree. A test that
   fails locally against a locally-modified `site/` or `tests/` file can pass on CI
   against the committed version; verify by temporarily stashing that one file and
   running the test, then unstashing.

## Pre-existing breakage vs your change

This repo's `main` gate can be red for many unrelated reasons at once (a lane lands
backend code that requires a field the committed test fixture doesn't supply; a UI
refactor stops rendering text a committed e2e spec expects). Unblocking every step can
mean editing several other lanes' files. Fix the one tied to your change, then stop and
report the rest rather than silently whack-a-mole across unrelated client-work files.
The chat fix will deploy automatically once the gate is green.
