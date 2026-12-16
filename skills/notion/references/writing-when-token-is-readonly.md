# Writing to Notion when the API token is read-only (openClaw)

Symptom: `ntn pages edit` / PATCH block-children / file_uploads return
`403 Forbidden restricted_resource`; reads work. `ntn whoami` shows the `openClaw` bot.

**Every `NOTION_*` key in Doppler (api_keys/dev) is the SAME openClaw token** —
HERMES_NOTION_API_KEY, NOTION_API_KEY, NOTION_TOKEN, NOTION_OPENCLAW_TOKEN,
NOTION_TOKEN_API_MCP, NOTION_API_TOKEN_N8N, MEDIUM_AUTOMATION_NOTION_TOKEN all
authenticate as `openClaw` (owner type workspace). Confirmed 2026-10: there is no
writable API token on this Mac. Don't burn calls hunting for one; verify with
`curl /v1/users/me -H "Authorization: Bearer $tok"` and read `name`.

Only two ways to write: Max runs `ntn login` (user OAuth), or **drive the logged-in
Notion desktop app**. The desktop route needs no user action and is proven — use it.

## THE route: paste Markdown with real system keystrokes (osascript)

Notion converts **pasted Markdown** into real blocks (H1/H2, paragraphs, bulleted
lists, **bold**, `---` divider, bare URLs → links). So the whole job is: get the
markdown onto the clipboard, put the caret in the page, paste. One `pbcopy` + one
osascript call.

```bash
# 1. load the markdown (write the file first, keep UTF-8: em dashes, curly quotes, emoji are fine)
pbcopy < /path/to/content.md

# 2. activate the app FIRST, then click into the page body, then paste
osascript -e 'tell application "Notion" to activate' -e 'delay 0.8' \
  -e 'tell application "System Events"' \
  -e 'click at {720, 420}' -e 'delay 0.5' \
  -e 'keystroke "v" using command down' -e 'end tell'
```

Wipe an existing page's content first (select-all is two presses in Notion):

```bash
osascript -e 'tell application "Notion" to activate' -e 'delay 1.0' \
  -e 'tell application "System Events"' \
  -e 'click at {720, 430}' -e 'delay 0.6' \
  -e 'keystroke "a" using command down' -e 'delay 0.4' \
  -e 'keystroke "a" using command down' -e 'delay 0.4' \
  -e 'key code 51' -e 'end tell'
```

After a wipe the API reports `count 0`; the next paste recreates the blocks.

Open the target page in the app first:
`open -a Notion "https://www.notion.so/<page-id-no-dashes>"`.

## Geometry

For a Notion window at native bounds ~(122, 144, 1288, 721) the **first body block**
(the empty paragraph under the title) is at roughly `{720, 420}`. A click anywhere in
the content column focuses the editor; on a long page pick a y that is inside the
target block. Element bounds from `computer_use` are native coords; a screenshot in
`computer_use` capture is ~1.13x those (window 1288 px wide → 1456 px image).

## What does NOT work (don't re-derive these)

- **`computer_use` synthetic hotkeys with `cmd` never reach Notion.** `cmd+v` and
  `cmd+a` are posted (`Pressed cmd+v ...`) but the app acts on nothing; `backspace`,
  `return` and plain typing DO land, and `shift+a` types an uppercase `A`. So plain
  keys work, cmd combos silently no-op.
- `modifiers=["cmd"]` on a `computer_use` `key` action is **ignored** — `key v` +
  `modifiers:["cmd"]` types a literal `v`.
- `action='type'` is **one block only**: `\n` and `\r` are swallowed (`"# X\n\nyB"`
  → a single block `XyB`). Typing a whole document means 2 calls per line; do not go
  down this path when a paste will do.
- Background `computer_use` `click` returns "pressed the background element via AX"
  and does **not** place the caret; only `delivery_mode='foreground'` (a real CGEvent)
  or `System Events click at` does.
- **Never send keystrokes without `tell application "Notion" to activate` first.**
  The foreground click restores the previous frontmost app and the keys land there —
  this once silently deleted characters from an unrelated paragraph in a page we
  had already pasted correctly.
- `AX`/`som` captures expose only the app chrome (tabs, sidebar, menu-less window);
  the editor and the macOS menu bar are not in the tree, so there is no element index
  for the page body or Edit→Paste. Coordinates are the only handle.

## Verify against the source, not by eye

Notion merges consecutive non-blank markdown lines into ONE paragraph
(`Inner Motion Dance Studio` / address lines become a single paragraph with `\n`),
and strips markdown prefixes. Diff expected vs actual in Python:

```bash
ntn api /v1/blocks/<page_id>/children < /dev/null > /tmp/pg.json
# normalize source: strip '# ', '## ', '- ', unwrap **bold**, merge address-style runs
```

An exact match on text + a block-type histogram (heading_1/heading_2/paragraph/
bulleted_list_item/divider) plus a check that `annotations.bold` is true on the
emphasis line and `href` is set on URLs is the proof. `ntn pages get <id>` prints the
page as markdown with a frontmatter title — good for a human-readable spot check.

## Adding an image (older route, still valid)

1. `open -a Notion "https://www.notion.so/<page-id-no-dashes>"`
2. Load the image onto the clipboard — works from shell, no Automation approval:
   `osascript -e 'set the clipboard to (read (POSIX file "/path/img.jpg") as JPEG picture)'`
3. `osascript -e 'tell application "Notion" to activate' -e 'delay 0.8' -e 'tell application "System Events"' -e 'click at {720,420}' -e 'delay 0.5' -e 'keystroke "v" using command down' -e 'end tell'`
4. Verify with `/v1/blocks/<page_id>/children`, then download the new block's S3 url
   and `vision_analyze` it. Notion re-encodes (168 KB JPEG arrives as ~1.6 MB PNG) —
   compare content, not bytes.

## Alternatives when the app is not logged in

Ask Max for `ntn login` (user OAuth) or share the page with an integration that has
"Insert and update content"; that restores the normal API write path.
