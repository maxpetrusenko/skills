#!/bin/bash
# Shared helpers for linkedin likes lane run 2026-10-11 r2
AB() { agent-browser --session li-p3 --cdp 9333 "$@"; }

stop_check() {
  if test -e /Users/maxsmacmini/.hermes/scripts/state/linkedin-lane.STOP || test -e /Users/maxsmacmini/.hermes/scripts/state/linkedin-likes.STOP; then
    echo "STOP_PRESENT"; return 3
  fi
  return 0
}

SORTNOW_JS='(() => { const els = [...document.querySelectorAll("[role=button], button")].map(el => (el.textContent||"").trim().replace(/\s+/g," ")).filter(t => /^Sort by/i.test(t)); return "SORTNOW|" + (els[0]||"none"); })()'
TAG_R_JS='(() => { document.querySelectorAll("[data-hermes-recent]").forEach(e=>e.removeAttribute("data-hermes-recent")); let cands=[]; document.querySelectorAll("[role=menuitem]").forEach(e=>{ const t=(e.textContent||"").trim().replace(/\s+/g," "); const r=e.getBoundingClientRect(); if (t === "Recent" && r.width>0 && r.height>0) cands.push(e); }); if (!cands.length) return "NO_VISIBLE_RECENT"; cands[cands.length-1].setAttribute("data-hermes-recent","1"); return "TAGGED"; })()'
TAG_C_JS='(() => { const els = [...document.querySelectorAll("[role=button], button")].filter(el => /^Sort by/i.test((el.textContent||"").trim().replace(/\s+/g," "))); if (!els.length) return "CTRL_NOTFOUND"; els[0].setAttribute("data-hermes-sort","1"); return "CTRL_TAGGED"; })()'
CLICK_FB_SORT_JS='(() => { const e = document.querySelector("[data-hermes-sort=\x271\x27]"); if (e) { e.click(); return "fb"; } return "none"; })()'
CLICK_FB_RECENT_JS='(() => { const e = document.querySelector("[data-hermes-recent=\x271\x27]"); if (e) { e.click(); return "fb"; } return "none"; })()'

# One switch pass. Returns: 2 = already on Recent, 0 = switched, 1 = not yet.
_try_switch() {
  local s tag
  s=$(AB eval "$SORTNOW_JS")
  if [[ "$s" == *Recent* ]]; then return 2; fi
  if [[ "$s" == *none* ]]; then AB wait 2500 >/dev/null; return 1; fi
  tag=$(AB eval "$TAG_R_JS")
  if [[ "$tag" == *TAGGED* ]]; then
    AB click "[data-hermes-recent='1']" >/dev/null 2>&1 || AB eval "$CLICK_FB_RECENT_JS" >/dev/null
    AB wait 3000 >/dev/null
  else
    AB eval "$TAG_C_JS" >/dev/null
    AB click "[data-hermes-sort='1']" >/dev/null 2>&1 || AB eval "$CLICK_FB_SORT_JS" >/dev/null
    AB wait 2000 >/dev/null
  fi
  s=$(AB eval "$SORTNOW_JS")
  if [[ "$s" == *Recent* ]]; then return 0; fi
  return 1
}

# Robust sort guard: the Sort control can be slow to mount after a fresh load.
# Wait for presence, retry tag/click up to 6x with JS-click fallback, and as a
# last resort reload once and retry 5x before failing.
ensure_recent2() {
  local t rc
  for t in 1 2 3 4 5 6; do
    _try_switch; rc=$?
    if [ "$rc" -eq 2 ]; then echo "SORT_OK"; return 0; fi
    if [ "$rc" -eq 0 ]; then echo "SORT_SWITCHED"; return 0; fi
  done
  AB reload >/dev/null; AB wait 5000 >/dev/null
  for t in 1 2 3 4 5; do
    _try_switch; rc=$?
    if [ "$rc" -ne 1 ]; then echo "SORT_SWITCHED_AFTER_RELOAD"; return 0; fi
  done
  echo "SORT_SWITCH_FAILED"
  return 1
}
