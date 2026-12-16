// AX role/title/description/value dumper for the mini Chrome over SSH.
// Usage: osascript -l JavaScript /tmp/ax_walk_roles.js
// Unlike the value-only walker (ax_walk.js), this prints EVERY element that
// has a non-empty role+title/description/value as:
//   [AXRole] T="title" D="description" V="value"
// Indispensable for finding clickable targets by their accessibility label
// (buttons, menu items, dialog actions) instead of guessing from bare text.
// Proven 2026-08-17: located the Medium drafts-row "Toggle actions menu"
// buttons, the "Delete story" menu button, and the confirm dialog's
// Cancel/Delete buttons.
function run() {
  const se = Application('System Events');
  const chrome = se.processes.byName('Google Chrome');
  let out = [];
  function wlk(el) {
    let rec = {};
    try { rec.role = el.role(); } catch (e) {}
    try { rec.title = el.title(); } catch (e) {}
    try { rec.desc = el.description(); } catch (e) {}
    try { rec.val = el.value(); } catch (e) {}
    if (rec.role) {
      const t = rec.title !== undefined && rec.title !== null ? String(rec.title) : '';
      const d = rec.desc !== undefined && rec.desc !== null ? String(rec.desc) : '';
      const v = rec.val !== undefined && rec.val !== null ? String(rec.val) : '';
      if (t.trim() !== '' || d.trim() !== '' || v.trim() !== '') {
        out.push('[' + rec.role + '] T="' + t + '" D="' + d + '" V="' + v.slice(0, 120) + '"');
      }
    }
    let kids;
    try { kids = el.uiElements(); } catch (e) { return; }
    for (let i = 0; i < kids.length; i++) wlk(kids[i]);
  }
  try {
    const cwins = chrome.windows();
    for (let i = 0; i < cwins.length; i++) {
      let nm = '';
      try { nm = String(cwins[i].name()); } catch (e) {}
      out.push('=== WINDOW ' + (i + 1) + ': ' + nm + ' ===');
      wlk(cwins[i]);
    }
  } catch (e) { return 'ERR: ' + e; }
  return out.join('\n') || 'NO_WALK_RESULT';
}
