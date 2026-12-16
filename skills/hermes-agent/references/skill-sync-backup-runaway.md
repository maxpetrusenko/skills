# Skill sync backup runaway cleanup

Use when `~/.hermes/backups` grows into tens or hundreds of GB, especially with many `skills-local-before-sync-*` directories.

Observed durable pattern on Max's MBP:

- `~/.hermes/scripts/hermes_skill_fleet_sync.sh` can create full local copies of `~/.hermes/skills` before fleet sync.
- Each backup can be close to 1GB when the skill library is large.
- A scheduled LaunchAgent such as `~/Library/LaunchAgents/com.hermes.skill-fleet-sync.plist` may be set for 30m but `WatchPaths` on `~/.hermes/skills` can also retrigger the job on every skill-tree mutation, creating burst intervals around 2 minutes.
- The right fix is not just deleting old backups. Patch the sync script so local backups default off, pruning runs on every sync, and remove `WatchPaths`/`QueueDirectories` from the skill-sync LaunchAgent unless there is a very specific reason to keep them.

Triage commands:

```bash
df -h "$HOME" /tmp 2>/dev/null || df -h /
du -sh "$HOME/.hermes/backups" "$HOME/.hermes" 2>/dev/null || true
du -sh "$HOME/.hermes/backups"/* 2>/dev/null | sort -h | tail -30
find "$HOME/.hermes/backups" -maxdepth 1 -type d -name 'skills-local-before-sync-*' -print | sort | tail -20
launchctl print "gui/$(id -u)/com.hermes.skill-fleet-sync" 2>/dev/null | sed -n '1,120p' || true
plutil -p "$HOME/Library/LaunchAgents/com.hermes.skill-fleet-sync.plist" 2>/dev/null || true
grep -R "WatchPaths\|QueueDirectories" "$HOME/Library/LaunchAgents/com.hermes.skill-fleet-sync.plist" "$HOME/.hermes/scripts/hermes_skill_fleet_sync.sh" 2>/dev/null || true
tail -180 "$HOME/.hermes/logs/hermes-skill-fleet-sync.log" 2>/dev/null || true
ps -axo pid,ppid,etime,stat,command | egrep -i '[h]ermes_skill_fleet_sync|[r]sync|[s]sh .*maxiclaw|[s]sh .*uniclaw|[s]sh .*contabo' | head -120
```

Emergency cleanup, keeping latest 3:

```bash
python3 - <<'PY'
from pathlib import Path
import shutil, time
base=Path.home()/'.hermes/backups'
items=sorted([p for p in base.iterdir() if p.is_dir() and p.name.startswith('skills-local-before-sync-')], key=lambda p:p.name)
keep=items[-3:]
remove=items[:-3]
print(f'keeping {len(keep)} latest: {[p.name for p in keep]}')
print(f'removing {len(remove)} old skill-sync backup dirs')
start=time.time()
for i,p in enumerate(remove,1):
    shutil.rmtree(p)
    if i % 25 == 0:
        print(f'removed {i}/{len(remove)}')
print(f'done in {time.time()-start:.1f}s')
PY
```

Durable script fix:

- In `~/.hermes/scripts/hermes_skill_fleet_sync.sh`, set:

```bash
LOCAL_BACKUP_MODE="${HERMES_SKILL_LOCAL_BACKUP_MODE:-none}"
LOCAL_BACKUP_KEEP="${HERMES_SKILL_LOCAL_BACKUP_KEEP:-3}"
```

- Ensure `prune_local_skill_backups` runs before `backup_local_skills`, so even backup-disabled runs still clean stale copies.
- Verify with:

```bash
bash -n "$HOME/.hermes/scripts/hermes_skill_fleet_sync.sh"
du -sh "$HOME/.hermes/backups" "$HOME/.hermes" 2>/dev/null || true
df -h "$HOME" /tmp 2>/dev/null || df -h /
```

Report shape:

- State exact before/after sizes for `~/.hermes/backups`, `~/.hermes`, and disk free.
- Name the scheduler and script path.
- Say whether a live runaway process remains.
- Avoid vague blame like "Hermes made backups"; identify the specific fleet skill-sync backup path.
