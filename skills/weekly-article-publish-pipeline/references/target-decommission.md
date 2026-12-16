# Safe Target Decommission

Step a target down so it can be restored later, without leaving running infrastructure, a live serving path back, or a policy violation.

1. **Preserve secrets.** Copy env to a private dir (`~/.agent-fleet/<project>/`, mode-0700 dir, mode-0600 files, gitignored). Never rebuild from memory. Also write a restore recipe (`manager/docs/<project>-restore-info.md`) naming the app IDs/UUIDs, service names, and image refs.
2. **Stop, don't delete.** Stop the production apps on the host (e.g. Coolify) and verify the live site returns 503. Keep the DNS record and app registration as the restoration hook. Deleting the app loses the restart path.
3. **Update the repo on a FEATURE branch, not `main`.** Inspect the deploy workflow first: if it triggers on `push: branches: [main]`, pushing `main` RESTARTS the stopped app. Push the decommission banner only to a feature branch.
4. **Remove from automation.** Delete the target from the CI schedule matrix and any weekday rotation, but keep it resolvable by explicit `--target` so a manual run still works.
5. **Mark + guard.** Set `status: decommissioned` in the deployment catalog and add a fail-fast guard in `select_target` so an explicit run errors clearly instead of proceeding.
6. **Name the real reason — policy before symptom.** A host is retired by standing policy at least as often as by breakage: the recurring case is an anonymous brand that must never resolve on another property's domain. Read the owning project's runbook/skill for that invariant BEFORE writing a restore path. If the host is policy-retired, the decommission record must say so (not "no DNS record"), and the restore recipe must point at a permitted host — the brand's own domain — never the retired one. A restore recipe that re-creates the violation is worse than no recipe.
7. **Make the receiver refuse the host; the rotation slot is not the guard.** Remove the host from the receiver's site/HOSTS map and drop its route patterns, then deploy. Removing only the target's rotation entry leaves the receiver still holding the host and its publish token, so recreating the DNS record silently re-enables serving brand content there. Regression: the retired host 404s on the blog index, the weekly index and the publish route while the token env var is still set, and every remaining host keeps serving (index 200, publish route 401 unauthenticated).
8. **Delete the host's published rows.** Records keyed to the retired host are the remaining footprint, and they block a future run for that host if it ever returns. Dump first (`select * from <table> where host='<host>'` -> a mode-0600 file beside the secrets backup) and confirm the local run packages on the runner still hold the article sources; then `delete from <table> where host='<host>'` and prove it with a `group by host` listing that no longer names the host.
9. **Remove the dead monitor, and repair a catalog that blocks the edit.** A monitor for a host that cannot resolve can never pass; drop it. If the catalog file already fails to parse, a whole-file write of it is refused on the PRE-EXISTING error elsewhere in the file (a scalar starting with a backtick is the usual offender): quote that line, re-validate with `yaml.safe_load`, then make your edit. Do not abandon the edit or bypass validation.

## Why

- A `main` push that triggers a deploy workflow silently re-enables an app you just stopped.
- Cloning secrets to disk then deleting the app makes restore a reverse-engineering exercise.
- Keeping the target in the rotation causes a failed publish every run.
- A receiver that still knows the host is a one-DNS-record path back from "dropped" to "serving".
- A restore recipe written without checking the policy that retired the host reinstates the exact thing the policy forbids.
