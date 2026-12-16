---
name: mercor-gui-driving
description: How an agent drives Mercor GUI work on uniclaw (Okta and Studio sign-in, Slack Masterball keep, Studio and Slack clicks). Use for any Mercor action that clicks in Chrome or Slack on uniclaw - "sign in", "click keep", "show me how you click", "drive Studio", "masterball".
---

# mercor-gui-driving

Rules for any Mercor action that clicks on uniclaw's screen. Max set these on 2026-11-27. Canonical copy: Notion, Mercor > Skills > "Mercor GUI driving". This file mirrors it.

## Rules
1. **Agent drives, visibly.** When Max is watching or asked to see it: real on-screen pointer, the app in front. He likes watching the agent work.
2. **No pauses between actions.** Take labels and commands from the recipe. No tool help, no tool listing, no re-reading the skill mid-run. One action per turn; read only the part of the page you need.
3. **One window.** Reuse the dedicated window (first tab Okta) when it exists; otherwise open one new window in Chrome Profile 1 ("[EXP] Maksym (mercor.expert)"), do every step in it, close it on success. Never reuse, reload or close Max's ticket windows. On needs_human leave the window open.
4. **Profile 1 only.** Drive it through the AppleScript/AX wrappers (`johto-typing-lock run -- fleet-gui-run osascript`, cua-driver at `/Applications/CuaDriver.app/Contents/MacOS/cua-driver`). Never launch Chrome. If a hook blocks an approach, use a compliant one or report.
5. **Unattended checks run the fixed script**; the agent takes over on a screen the script does not recognise.
6. **Log step timings.** Done means the page was read back after the last click.
7. **Gate.** Unattended runs wait while a lane turn is running, the typing lock is held, or the machine saw input in the last 60 s. Take the run lock before touching the GUI.
8. **Never** click release, drop, unclaim or leave. Never type or read a password; autofill dropdown only. Nothing on screen that names automation.

## Known flows (labels verified live 2026-11-27)
- **Sign-in:** recipe `~/.claude/skills/sign-in/sites/mercor.md`. Okta first, in the dedicated Profile 1 window whose first tab is the Okta page (new window only if none exists; Studio is launched from the Okta tile there): button "Sign in with Okta FastPass". After the push is sent, wait for Max up to 5 minutes per push, reading the page every 5 seconds; resend only on an expiry, up to 3 pushes; never close or report early. Send no Telegram about pushes or sign-in. Dashboard title "My Apps Dashboard | c-mercor". Tile link "launch app Studio". Studio signed in = `/annotator` URL with nav "Tasks", "Project Guide", "Announcements". Signed in means both Okta and Studio, seen in this run. Script: `python3 ~/.agent-fleet/bin/johto_studio_session.py run --now`.
- **Masterball keep:** Slack workspace E09EQ48AGDV, DM D0CKC5TRVB7 ("Masterball" in the sidebar). Message "You've held Task <id> for 24 hours. Do you want to keep working on it? Either way it will be released in 12 hours at <time>." Buttons "Yes, keep it" / "No, release it". Click "Yes, keep it" only. Reply "This task has already been moved to a different status." means the task is gone; finished, no alert. Keep does not stop the 36 h release; a saved Studio edit does. Script: `~/.agent-fleet/bin/johto_masterball.py`.
- **Claim task:** start Insightful first (`johto-insightful-start --reason "claim <name>"`), confirm unowned with `johto-studio-read <task_id>` (status "Ready to Claim", empty current_labeler_id). Open one new Profile 1 window with `johto_studio_fast.Driver(load_sso()).open_window(<https://studio.mercor.com/annotator/tasks/<task_id>?campaignId=<camp>&world_id=<world>>)`, snapshot it, click the AXButton labelled exactly "Claim Task" by element_token (no pixel mouse, johto_ui.py would navigate Max's tab instead). Read back: "Claim Task" is gone, "Submit for Review" appears, task status "Writing", owner is Max's uid, and `studio-ping` makes studio-mine.json list the task.
- **Keepalive right after a claim:** call `johto_keepalive.keepalive_task({"id": <task_id>, "age": 0.0}, <uid>, {})` in python3 on uniclaw. It re-saves field_version with its current value (PATCH 200) and moves updated_at, so the 36 h clock restarts. Screenshot with cua `get_window_state` using `include_accessibility_tree:false` and `screenshot_out_file` (screencapture -l fails), then close the window with `Driver.close()`.
- **Window stops matching the task (2026-11-27, 3arze0tn):** the typing guard said "not the task page" or "0 windows show this task page" because the recorded cua window (15161) no longer existed; Chrome listed only Max's window. Restore: open one new Profile 1 window with `johto_studio_fast.Driver(load_sso()).open_window(<task url with campaignId and world_id>)`, then `johto-precheck-target <task> --window <new id> --run <run> --name <studio name> --record`.
- **Before typing a fix after a stale read:** run `johto-span-edit ... --dry-run` in the fresh window first. A new window loads the saved server text, so a field that looked truncated may already be complete (ops=0); confirm with `johto-studio-verify` and `johto-studio-read` updated_at instead of retyping.

## New flow
Drive it with the agent once, visibly. Write the labels and commands that worked into this file under Known flows, so the next run does not rediscover them.
