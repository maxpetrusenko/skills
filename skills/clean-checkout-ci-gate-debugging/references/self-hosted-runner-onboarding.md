# Onboarding a new self-hosted runner onto a host that already has runners

For a repo with no CI at all, or one that should build on the builder box instead of a hosted runner.
Copy the layout of the runners already there — the host already solved auth, service management and
browser deps, and matching it avoids inventing a second pattern.

## Reconnaissance first

```sh
ssh <host> 'systemctl list-units "actions.runner*" --no-pager --plain | head'
ssh <host> 'ls -d /opt/actions-runner/*/; cat /opt/actions-runner/<existing>/.runner | head -c 300'
ssh <host> 'systemctl cat actions.runner.<org>-<repo>.<name>.service | grep -E "^(User|WorkingDirectory|ExecStart)"'
ssh <host> 'id; which docker; node -v'
```

This tells you the runner root (`/opt/actions-runner/<name>` per runner), the USER the services run as
(usually a dedicated `ghrunner`, not root), and whether that user has sudo. Check that last one
(`sudo -n -l -U <user>`) BEFORE writing the setup script — it decides how the service gets installed.
A runner directory holding a `.runner` file is already registered; the runner binary tarball is the same
for every instance, so copying an existing directory is faster and more faithful than re-downloading.

## The bring-up, in order

1. **Registration token** (short-lived, ~1h, and the repo needs ADMIN):
   `gh api -X POST /repos/<owner>/<repo>/actions/runners/registration-token --jq .token`.
   Move it to the host over stdin (`ssh host 'cat > /tmp/tok' < local-tok`), never as an argv value, and
   delete it after configuring.
2. **Copy the binaries** from an existing runner dir into `/opt/actions-runner/<new-name>`, excluding the
   registration state and work dirs: `.runner .credentials .credentials_rsaparams _work _diag .service
   .env .path .pid`.
3. **Strip the copied state by hand too.** `--exclude` patterns are easy to get subtly wrong (a leftover
   `.runner_migrated` is enough), and `config.sh` then refuses with *"Cannot configure the runner because
   it is already configured. To reconfigure the runner, run './config.sh remove' first."* Delete
   `.runner .runner_migrated .credentials .credentials_rsaparams .env .path .service .pid` explicitly,
   then `chown -R <user>:<user>` the directory.
4. **Configure as the runner user, never root.** `config.sh` aborts with *"Must not run with sudo"* (and
   the same as real root). Run it through `runuser -u <user> -- env HOME=/home/<user> bash -lc '...'`:
   `./config.sh --url https://github.com/<owner>/<repo> --token "$(cat $TOK)" --name <name>
   --labels <label> --work _work --unattended --replace`.
   `--labels <label>` ADDS to the default set, so `runs-on: [self-hosted, <label>]` still matches and stays
   readable.
5. **Install the service from root, naming the user**: `./svc.sh install <user>`. Run as root, `svc.sh`
   would write `User=root` into the unit; run as the runner user it needs sudo they may not have. Passing
   the username is what reproduces the existing units.
6. **Verify from GitHub's side, not from the service being "active"**:
   `gh api /repos/<owner>/<repo>/actions/runners --jq '.runners[] | {name, status, busy, labels: [.labels[].name]}'`
   should show the new name `online` with the custom label.

## Host prerequisites for browser jobs (one-time, as root)

The runner user usually has no sudo, so anything needing apt must be installed up front — as root:

```sh
apt-get install -y xvfb                     # headed Chromium under a virtual display
cd /tmp && npx -y playwright@<version> install-deps chromium   # OS libs for the browser
```

Browsers themselves come from the `npx playwright install chromium` step inside each workflow and are
cached per runner user in `~/.cache/ms-playwright`, so only the first run pays for the download. Record
these prerequisites in the workflow header: the next person to add a job will otherwise debug them again.

## The workflow shape that fits this repo

- Two jobs, both `runs-on: [self-hosted, <label>]`, `timeout-minutes` set, `concurrency` keyed on the ref
  with `cancel-in-progress` (a push and its `pull_request` duplicate otherwise both queue).
- Website job: install harness deps, install the app's deps in its own directory (`npm ci --prefix
  <app-dir>` — a repo with a separate app dir has no workspaces, so a root install does not cover it),
  build, install Chromium, run the suite.
- Unit/guard job: harness deps only, `PLAYWRIGHT_SKIP_WEBSERVER` at job level, one step per group, and the
  headed/browser specs in their own step with their env gate and `--workers=1`.
- `actions/upload-artifact` on `if: failure()` for `test-results/` — otherwise the first CI-only failure
  costs a code push to see a screenshot.
- `permissions: contents: read` on a job that only reads and tests.

## Pitfalls

- Treating `systemd` reporting the service `active` as proof the runner works; only GitHub's runner list
  says whether jobs will be picked up.
- Writing the registration token into a script, a commit, or a shell history — pipe it in, then delete it.
- Reusing a job that has app deps for specs that need none, and vice versa: the dep-less job fails on the
  harness's `webServer`, and the dep-full job pays minutes for nothing.
- Adding a self-hosted runner to a public repo: it executes pull-request code on your host. Fine for a
  private repo with the owner's own branches; re-check before widening the trigger.
