# Medium draft deletion via System Events AX clicks over SSH (proven 2026-08-17)

The read-only AX lane over SSH (see `read-only-ax-reads-over-ssh.md`) is NOT
read-only: the same `System Events` process performs AXPress clicks. This run
deleted a malformed stray Medium draft (title landed in the BODY instead of the
title field — 5612a9e118dc "Tap Water" leftover) end-to-end via SSH from the
main Mac, with no hermes worker and no computer_use. Chrome window state was
restored to exactly the pre-task 7 tabs afterwards.

## When to use

- Deleting/correcting a Medium draft on the mini Chrome without dispatching a
  worker and without killing Chrome: three-dot menu → Delete story → confirm.
- Any mutation on a logged-in web page where JS-from-AppleScript is blocked but
  System Events Accessibility is granted.

## Files (scp to mini:/tmp/, run via ssh)

- `scripts/ax_click.js` — click first element matching a regex over
  title/description/value (AXPress fallback). THE mutation primitive.
- `scripts/ax_walk_roles.js` — dump `[role] T= D= V=` for every non-empty AX
  element; use to locate buttons/menu items by label.
- `ax_walk.js` (from read-only reference) — value-only text dump for reading
  page/editor content.
- Tab ops: `tab_list.applescript`, `open_tab.applescript`,
  `close_tab.applescript` (by URL), `close_idx.applescript` (by index),
  `switch_tab.applescript` — all in the read-only reference's patterns.

## Flow (verified 2026-08-17)

1. **Enumerate tabs** (`tab_list`): find the editor tab
   `https://medium.com/p/<id>/edit` and its index.
2. **Verify it's the malformed draft BEFORE deleting** — cheap heuristics that
   need no field inspection:
   - Editor tab title = **"New story – Medium"** → title field is EMPTY
     (Medium names the tab "Editing <title>" only when a title exists).
   - `ax_walk.js` on the active editor tab: first body line equals the article
     title → the title landed in the body. That pair = confirmed malformed.
3. **Open the drafts list in a NEW tab**
   (`open_tab.applescript "https://medium.com/me/stories/drafts"` — becomes
   active). Text-walk it: the stray row shows Status **"Updated just now"**
   while scheduled rows show "Scheduled <date>" — never touch Scheduled rows.
4. **Locate the row's three-dot button** via `ax_walk_roles.js`: each table row
   exposes `[AXButton] D="Toggle actions menu"`. AX tree order == document
   order, so the FIRST "Toggle actions menu" button belongs to the FIRST table
   row. CAUTION: the page's "Latest" duplicate column re-renders every row with
   its OWN "Toggle actions menu" buttons LATER in the tree — click only the
   first N (N = real table rows), never the later block.
5. **Click** (`ax_click.js "Toggle actions menu"`), sleep 2–3s, re-walk. The
   popup menu items render as `[AXButton]` with T= labels — "Copy link",
   "Edit story", **"Publish"**, **"Delete story"**, etc. — NOT as AXMenuItems.
6. **Click "Delete story"** (`ax_click.js "Delete story"`), sleep 3s. A
   confirmation dialog appears: "Are you sure you want to delete this post?
   This action cannot be undone." with `[AXButton] T="Cancel"` and
   `[AXButton] T="Delete"` near the top of the tree.
7. **Confirm with an ANCHORED pattern** (`ax_click.js "^Delete$"`) — unanchored
   "Delete" would match the dialog's "Delete story" heading first.
8. **Verify twice**: (a) re-walk the drafts list → row title gone; (b) open
   `https://medium.com/p/<id>/edit` in a temp tab → page shows **"Not Found –
   Medium … The author deleted this Medium story"** = definitive.
9. **Cleanup**: close the stray editor tab and temp tabs. When TWO tabs share a
   URL (e.g. pre-existing `medium.com/me/stories` vs a temp drafts tab),
   close BY INDEX (`close_idx.applescript`), never by URL — close-by-URL hits
   the first match, which may be the pre-existing tab you must keep.

## Pitfalls

- **Shell quoting**: the regex arg travels inside an ssh single-quoted command;
  any `'` in it (or in a compound grep like `can\'t`) breaks the outer quoting
  ("unexpected EOF while looking for matching `'`"). Keep patterns simple; grep
  alternations without apostrophes.
- **`-1719 Can't get tab N. Invalid index`** during sequential close loops =
  index shift after earlier closes; the earlier close landed. Re-enumerate and
  treat as success (matches SKILL.md rule 17's note).
- **Menu/dialog render asynchronously** — always sleep between click and the
  next walk; a walk run too early shows no menu items.
- **Never click "Publish"** (it sits right next to "Delete story" in the menu);
  never act on rows whose Status says "Scheduled".
- **AX tree of the editor**: value-only walk prints the body starting at the
  title line, so a title-in-body draft is visible immediately — no need to
  probe the title input separately.
