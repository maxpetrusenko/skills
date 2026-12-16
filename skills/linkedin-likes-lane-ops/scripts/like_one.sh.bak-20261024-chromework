#!/bin/bash
# LinkedIn likes lane: one targeted like with full verification.
# usage: bash like_one.sh <targets_file> <id>
# targets_file: pipe-delimited lines: id|token|name|url|needle
# env: MAXTRIES (find-sweep scroll steps, default 18; ~45 for old/deep targets)
set -u
TF="${1:?need targets file}"; ID="${2:?need target id}"
SCRATCH="$(cd "$(dirname "$TF")" && pwd)"; TF="$SCRATCH/$(basename "$TF")"
cd "$SCRATCH" || exit 1
TOK=""; NAME=""; URL=""; NEEDLE=""
while IFS='|' read -r tid ttok tname turl tneedle; do
  [ "$tid" = "$ID" ] && { TOK="$ttok"; NAME="$tname"; URL="$turl"; NEEDLE="$tneedle"; break; }
done < "$TF"
[ -n "$TOK" ] || { echo "UNKNOWN_ID $ID"; exit 1; }
echo "TARGET|$ID|$NAME"
S1=/Users/maxsmacmini/.hermes/scripts/state/linkedin-lane.STOP
S2=/Users/maxsmacmini/.hermes/scripts/state/linkedin-likes.STOP
g() { if test -e "$S1" || test -e "$S2"; then echo STOP_PRESENT; exit 3; fi }
AB() { agent-browser --session li-p3 --cdp 9333 "$@"; }

g
AB tab engage-likes >/dev/null
HR=$(AB eval 'location.href')
case "$HR" in *"/feed"*) : ;; *) AB open "https://www.linkedin.com/feed/" >/dev/null; AB wait 4000 >/dev/null;; esac

SORT_TXT='(() => { const els = [...document.querySelectorAll("[role=button], button")].map(el => (el.textContent||"").trim().replace(/\s+/g," ")).filter(t => /^Sort by/i.test(t)); return "SORTNOW|" + (els[0]||"none"); })()'
ensure_recent() {
  SN=$(AB eval "$SORT_TXT")
  case "$SN" in *"Sort by: Recent"*) return 0;; esac
  AB eval '(() => { const els = [...document.querySelectorAll("[role=button], button")].filter(el => /^Sort by/i.test((el.textContent||"").trim().replace(/\s+/g," "))); if (!els.length) return "SORTCTRL_NOTFOUND"; els[0].setAttribute("data-hermes-sort","1"); return "SORTCTRL_TAGGED"; })()' >/dev/null
  AB click "[data-hermes-sort='1']" >/dev/null; AB wait 2000 >/dev/null
  AB eval '(() => { let n=0; for (const it of document.querySelectorAll("[role=menuitem], [role=menuitemradio]")) { const t=(it.textContent||"").trim().replace(/\s+/g," "); const r=it.getBoundingClientRect(); if (t.startsWith("Recent") && r.width>0 && r.height>0) { it.setAttribute("data-hermes-recent","1"); n++; } } return "MENU|"+n; })()' >/dev/null
  AB click "[data-hermes-recent='1']" >/dev/null; AB wait 3200 >/dev/null
}
ensure_recent; echo "ensure|$(AB eval "$SORT_TXT")"

FIND_JS='(() => { const tok = "__TOK__"; const needle = "__NDL__"; const norm = s => (s||"").replace(/[^\x20-\x7E]/g," ").replace(/[\x22\x27\x60]/g," ").replace(/\s+/g," ").trim().toLowerCase(); const cards = [...document.querySelectorAll("div[role=listitem]")]; for (const c of cards) { let hit = false; for (const e of c.querySelectorAll("[componentkey]")) { if ((e.getAttribute("componentkey")||"").includes(tok)) { hit = true; break; } } if (!hit) continue; const rb = [...c.querySelectorAll("button")].find(b => (b.getAttribute("aria-label")||"").startsWith("Reaction button state")); if (!rb) return "NOBTN"; const head = (c.innerText||"").replace(/\s+/g," ").slice(0,80); if (/promoted|suggested/i.test(head)) return "SKIP|promoted|" + head; const st = rb.getAttribute("aria-label")||""; if (!st.toLowerCase().includes("no reaction")) return "SKIP|state|" + st; const tEl = c.querySelector("[data-testid=expandable-text-box]"); const text = norm(tEl ? tEl.textContent : ""); const nn = norm(needle).slice(0,40); if (text.slice(0,40) !== nn) return "SKIP|textmismatch|" + text.slice(0,70); rb.setAttribute("data-hermes-target","1"); rb.scrollIntoView({block: "center"}); return "TAGGED|" + st + "|" + text.slice(0,70); } return "NOTFOUND"; })()'
READ_JS='(() => { const tok = "__TOK__"; const norm = s => (s||"").replace(/[^\x20-\x7E]/g," ").replace(/[\x22\x27\x60]/g," ").replace(/\s+/g," ").trim().toLowerCase(); const cards = [...document.querySelectorAll("div[role=listitem]")]; for (const c of cards) { let hit = false; for (const e of c.querySelectorAll("[componentkey]")) { if ((e.getAttribute("componentkey")||"").includes(tok)) { hit = true; break; } } if (!hit) continue; const rb = [...c.querySelectorAll("button")].find(b => (b.getAttribute("aria-label")||"").startsWith("Reaction button state")); const tEl = c.querySelector("[data-testid=expandable-text-box]"); const text = norm(tEl ? tEl.textContent : ""); return "STATE|" + (rb ? (rb.getAttribute("aria-label")||"") : "none") + "|" + text.slice(0,60); } return "NOTFOUND"; })()'
CHECK_JS='(() => { const needle = "__NDL__"; const norm = s => (s||"").replace(/[^\x20-\x7E]/g," ").replace(/[\x22\x27\x60]/g," ").replace(/\s+/g," ").trim().toLowerCase(); const txt = norm(document.body.innerText); const n = norm(needle); for (const L of [45,32,22,15]) { const k = n.slice(0,L); if (k.length >= 15) { const i = txt.indexOf(k); if (i >= 0) return "HIT|" + txt.slice(Math.max(0,i-90), i+50); } } return "MISS|" + location.href.slice(0,80); })()'
FIND_JS=${FIND_JS//__TOK__/$TOK}; FIND_JS=${FIND_JS//__NDL__/$NEEDLE}
READ_JS=${READ_JS//__TOK__/$TOK}
CHECK_JS=${CHECK_JS//__NDL__/$NEEDLE}

MAXTRIES="${MAXTRIES:-18}"
MS=$((8000 + RANDOM % 17001)); echo "pause_ms=$MS"; AB wait $MS
g
AB eval '(() => { document.querySelectorAll("[data-hermes-target]").forEach(e => e.removeAttribute("data-hermes-target")); return "cleared"; })()' >/dev/null
AB eval '(() => { const m = document.querySelector("main"); m.scrollTop = 0; m.dispatchEvent(new Event("scroll")); return "top"; })()' >/dev/null
AB wait 800 >/dev/null
OUT=""
for i in $(seq 1 "$MAXTRIES"); do
  OUT=$(AB eval "$FIND_JS")
  echo "FIND|try$i|$OUT"
  case "$OUT" in *TAGGED*) break;; esac
  case "$OUT" in *SKIP*) echo "ABORT_SKIP|$OUT"; exit 5;; esac
  AB eval '(() => { const m = document.querySelector("main"); m.scrollTop += 800; m.dispatchEvent(new Event("scroll")); return "at"; })()' >/dev/null
  AB wait 900 >/dev/null
done
case "$OUT" in *TAGGED*) : ;; *) echo "ABORT_NOTFOUND $ID"; exit 4;; esac

g
CO=$(AB click "[data-hermes-target='1']" 2>&1); echo "CLICK|$CO"
case "$CO" in *"✓"*) : ;;
*) echo "click retry via re-find"; OUT2=$(AB eval "$FIND_JS"); echo "RE|$OUT2"
   case "$OUT2" in *TAGGED*) CO2=$(AB click "[data-hermes-target='1']" 2>&1); echo "CLICK2|$CO2"; case "$CO2" in *"✓"*) : ;; *) echo "CLICKFAIL2 $ID"; exit 7;; esac ;; *) echo "CLICKFAIL $ID"; exit 7;; esac ;;
esac
AB wait 5000 >/dev/null
OUT3=$(AB eval "$READ_JS"); echo "POSTSTATE|$OUT3"
AB open "https://www.linkedin.com/in/max-petrusenko-40574b4a/recent-activity/reactions/" >/dev/null
AB wait 4000 >/dev/null
C1=$(AB eval "$CHECK_JS"); echo "check1|$C1"
H=0; case "$C1" in *HIT*) H=1;; esac
if [ $H -eq 0 ]; then
  AB wait 12000 >/dev/null; AB reload >/dev/null; AB wait 3000 >/dev/null
  C2=$(AB eval "$CHECK_JS"); echo "check2|$C2"; case "$C2" in *HIT*) H=1;; esac
  if [ $H -eq 0 ]; then
    AB wait 18000 >/dev/null; AB reload >/dev/null; AB wait 3000 >/dev/null
    C3=$(AB eval "$CHECK_JS"); echo "check3|$C3"; case "$C3" in *HIT*) H=1;; esac
  fi
fi
V=false; [ $H -eq 1 ] && V=true
KEY="${NAME}: ${NEEDLE:0:60}"
echo "RESULT|id=$ID|H=$H|V=$V"; echo "KEY|$KEY"
python3 ~/.hermes/scripts/linkedin_engage_context.py record likes --action like --url "$URL" --key "$KEY" --name "$NAME" --verified $V
printf '%s\t%s\t%s\t%s\n' "$(date +%H:%M:%S)" "$ID" "$V" "$KEY" >> runlog.tsv
AB back >/dev/null; AB wait 2500 >/dev/null
HR=$(AB eval 'location.href')
case "$HR" in *"/feed"*) : ;; *) AB open "https://www.linkedin.com/feed/" >/dev/null; AB wait 3000 >/dev/null;; esac
ensure_recent; echo "AFTERBACK|$(AB eval "$SORT_TXT")"
echo "DONE $ID"
