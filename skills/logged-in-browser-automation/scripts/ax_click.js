// AX click helper for the mini Chrome over SSH (System Events lane).
// Usage: osascript -l JavaScript /tmp/ax_click.js "<regex>"
// Clicks the FIRST element in tree order whose title, description, or value
// matches the case-insensitive regex. Falls back to AXPress if .click() throws.
// Returns CLICKED:/PRESSED:/NOT_FOUND:/CLICK_ERR:.
// Proven 2026-08-17: drove a full Medium draft deletion (three-dot menu,
// "Delete story" item, confirm-dialog "Delete" button) without a worker.
// Pitfalls:
//  - Pass SIMPLE patterns (no single quotes, no shell metacharacters) — the
//    arg travels inside an ssh single-quoted command.
//  - Anchor to disambiguate: "^Delete$" for the confirm button vs the
//    "Delete story" heading; "^Delete story$" for the menu item vs "Copy link".
//  - Menu/dialog elements render asynchronously: sleep 2-3s after clicking
//    before walking for the next target.
function run(argv) {
  const se = Application('System Events');
  const chrome = se.processes.byName('Google Chrome');
  const pat = new RegExp(argv[0], 'i');
  function find(el) {
    let hit = null;
    try {
      const cands = [el.title(), el.description(), el.value()].filter(x => x !== null && x !== undefined);
      for (const c of cands) {
        if (pat.test(String(c))) { hit = el; break; }
      }
    } catch (e) {}
    if (hit) return hit;
    let kids;
    try { kids = el.uiElements(); } catch (e) { return null; }
    for (let i = 0; i < kids.length; i++) {
      const h = find(kids[i]);
      if (h) return h;
    }
    return null;
  }
  const win = chrome.windows()[0];
  const el = find(win);
  if (!el) return 'NOT_FOUND: ' + argv[0];
  try {
    el.click();
    return 'CLICKED: ' + argv[0];
  } catch (e) {
    try {
      el.performAction('AXPress');
      return 'PRESSED: ' + argv[0];
    } catch (e2) {
      return 'CLICK_ERR: ' + e + ' / ' + e2;
    }
  }
}
