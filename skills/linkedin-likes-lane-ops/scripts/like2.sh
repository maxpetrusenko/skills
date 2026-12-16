#!/bin/bash
# LinkedIn likes lane v2.2 (2026-10-14): like with server-persistence check + reactions verify.
# Uses session li-p3-likes (isolated from connect lane) and tab t2 (our feed tab).
# usage: MAXTRIES=40 bash like2.sh <targets_file> <id>
set -u
TF="${1:?need targets file}"; ID="${2:?need target id}"
SCRATCH="$(cd "$(dirname "$TF")" && pwd)"; TF="$SCRATCH/$(basename "$TF")"
cd "$SCRATCH" || exit 1
TOK=""; NAME=""; URL=""; NEEDLE=""
while IFS='|' read -r tid ttok tname turl tneedle; do
  [ "$tid" = "$ID" ] && { TOK="$ttok"; NAME="$tname"; URL="$turl"; NEEDLE="$tneedle"; break; }
done < "$TF"
[ -n "$TOK" ] || { echo "UNKNOWN_ID $ID"; exit 1; }
echo "TARGET2|$ID|$NAME"
echo "LIKE2_START $(date '+%H:%M:%S') $ID"
S1=/Users/maxsmacmini/.hermes/scripts/state/linkedin-lane.STOP
S2=/Users/maxsmacmini/.hermes/scripts/state/linkedin-likes.STOP
source ./ab_lib.sh
AB() { agent-browser --session li-p3-likes --cdp 9333 "$@"; }
# sanity guard: any long-running (>=45s) agent-browser client on OUR session (should be none)
other_lane_guard() {
  local hits
  hits=$(ps -eo etime=,command= | grep "agent-browser --session li-p3-likes" | grep -- "--cdp" | grep -v grep | awk '{ split($1,a,":"); s=a[1]*60+a[2]; if (length(a)==3) s=a[1]*3600+a[2]*60+a[3]; if ($1 ~ /-/) s=99999; if (s>=45) print }')
  if [ -n "$hits" ]; then echo "OTHER_LANE_ACTIVE|$hits"; return 9; fi
  return 0
}
g() { if test -e "$S1" || test -e "$S2"; then echo STOP_PRESENT; exit 3; fi; other_lane_guard || exit 9; AB tab t2 >/dev/null 2>&1; }

g
AB tab t2 >/dev/null 2>&1
HR0=$(AB eval 'location.href'); echo "INIT_TAB|$HR0"
AB open "https://www.linkedin.com/feed/" >/dev/null; AB wait 6000 >/dev/null
HR=$(AB eval 'location.href')
case "$HR" in
  *"authwall"*|*"/login"*|*"checkpoint"*|*"challenge"*) echo "AUTH_ISSUE|$HR"; exit 8;;
  *"/feed"*) : ;;
  *) echo "INIT_WRONG_PAGE|$HR"; AB open "https://www.linkedin.com/feed/" >/dev/null; AB wait 5000 >/dev/null;;
esac

SORT_TXT='(() => { const els = [...document.querySelectorAll("[role=button], button")].map(el => (el.textContent||"").trim().replace(/\s+/g," ")).filter(t => /^Sort by/i.test(t)); return "SORTNOW|" + (els[0]||"none"); })()'
ensure_recent2 || echo SORT_WARN
echo "ensure|$(AB eval "$SORT_TXT")"

FIND_JS='(() => { const tok = "__TOK__"; const needle = "__NDL__"; const norm = s => (s||"").replace(/[^\x20-\x7E]/g," ").replace(/[\x22\x27\x60]/g," ").replace(/\s+/g," ").trim().toLowerCase(); const cards = [...document.querySelectorAll("div[role=listitem]")]; for (const c of cards) { let hit = false; for (const e of c.querySelectorAll("[componentkey]")) { if ((e.getAttribute("componentkey")||"").includes(tok)) { hit = true; break; } } if (!hit) continue; const rb = [...c.querySelectorAll("button")].find(b => (b.getAttribute("aria-label")||"").startsWith("Reaction button state")); if (!rb) return "NOBTN"; const head = (c.innerText||"").replace(/\s+/g," ").slice(0,80); if (/promoted|suggested/i.test(head)) return "SKIP|promoted|" + head; const st = rb.getAttribute("aria-label")||""; if (!st.toLowerCase().includes("no reaction")) return "SKIP|state|" + st; const tEl = c.querySelector("[data-testid=expandable-text-box]"); const text = norm(tEl ? tEl.textContent : ""); const nn = norm(needle).slice(0,40); if (text.slice(0,40) !== nn) return "SKIP|textmismatch|" + text.slice(0,70); rb.setAttribute("data-hermes-target","1"); rb.scrollIntoView({block: "center"}); return "TAGGED|" + st + "|" + text.slice(0,70); } return "NOTFOUND"; })()'
PROBE_JS='(() => { const tok = "__TOK__"; const cards = [...document.querySelectorAll("div[role=listitem]")]; for (const c of cards) { let hit = false; for (const e of c.querySelectorAll("[componentkey]")) { if ((e.getAttribute("componentkey")||"").includes(tok)) { hit = true; break; } } if (!hit) continue; const rb = [...c.querySelectorAll("button")].find(b => (b.getAttribute("aria-label")||"").startsWith("Reaction button state")); return "S|" + (rb ? (rb.getAttribute("aria-label")||"") : "none"); } return "NF"; })()'
CHECK_JS='(() => { const needle = "__NDL__"; const norm = s => (s||"").replace(/[^\x20-\x7E]/g," ").replace(/[\x22\x27\x60]/g," ").replace(/\s+/g," ").trim().toLowerCase(); const txt = norm(document.body.innerText); const n = norm(needle); for (const L of [45,32,22,15]) { const k = n.slice(0,L); if (k.length >= 15) { const i = txt.indexOf(k); if (i >= 0) return "HIT|" + txt.slice(Math.max(0,i-90), i+50); } } return "MISS|" + location.href.slice(0,80); })()'
FIND_JS=${FIND_JS//__TOK__/$TOK}; FIND_JS=${FIND_JS//__NDL__/$NEEDLE}
PROBE_JS=${PROBE_JS//__TOK__/$TOK}
CHECK_JS=${CHECK_JS//__NDL__/$NEEDLE}

MAXTRIES="${MAXTRIES:-40}"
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

# Persistence check: let the request settle, then confirm on a FRESH reload of the feed
AB wait 12000 >/dev/null
AB reload >/dev/null; AB wait 5000 >/dev/null
ensure_recent2 >/dev/null 2>&1 || true
PERSIST=0; PREASON="nf"
for i in $(seq 1 40); do
  PR=$(AB eval "$PROBE_JS")
  case "$PR" in *": Like"*) echo "PERSIST1|try$i|$PR"; PERSIST=1; PREASON="liked"; break;; esac
  case "$PR" in *": no reaction"*) echo "PERSIST1|try$i|$PR"; PREASON="reverted"; break;; esac
  AB eval '(() => { const m = document.querySelector("main"); m.scrollTop += 800; m.dispatchEvent(new Event("scroll")); return "at"; })()' >/dev/null
  AB wait 800 >/dev/null
done

if [ "$PERSIST" -eq 0 ]; then
  echo "persist-check: not confirmed on fresh read ($PREASON); one re-click attempt"
  g
  AB eval '(() => { document.querySelectorAll("[data-hermes-target]").forEach(e => e.removeAttribute("data-hermes-target")); const m = document.querySelector("main"); m.scrollTop = 0; m.dispatchEvent(new Event("scroll")); return "top"; })()' >/dev/null
  AB wait 800 >/dev/null
  OUT3=""
  for i in $(seq 1 44); do
    OUT3=$(AB eval "$FIND_JS")
    echo "REFIND|try$i|$OUT3"
    case "$OUT3" in *TAGGED*) break;; esac
    case "$OUT3" in *SKIP*) break;; esac
    AB eval '(() => { const m = document.querySelector("main"); m.scrollTop += 800; m.dispatchEvent(new Event("scroll")); return "at"; })()' >/dev/null
    AB wait 900 >/dev/null
  done
  case "$OUT3" in *TAGGED*)
    g; CO3=$(AB click "[data-hermes-target='1']" 2>&1); echo "CLICK3|$CO3"
    AB wait 12000 >/dev/null; AB reload >/dev/null; AB wait 5000 >/dev/null; ensure_recent2 >/dev/null 2>&1 || true
    for i in $(seq 1 40); do
      PR=$(AB eval "$PROBE_JS")
      case "$PR" in *": Like"*) echo "PERSIST2|try$i|$PR"; PERSIST=1; PREASON="liked"; break;; esac
      case "$PR" in *": no reaction"*) echo "PERSIST2|try$i|$PR"; PREASON="reverted2"; break;; esac
      AB eval '(() => { const m = document.querySelector("main"); m.scrollTop += 800; m.dispatchEvent(new Event("scroll")); return "at"; })()' >/dev/null
      AB wait 800 >/dev/null
    done ;;
  *) echo "REFIND_MISS - cannot re-click" ;;
  esac
fi
echo "PERSIST=$PERSIST reason=$PREASON"

# Reactions page verification with lazy-load scrolling
V=false; H=0
if [ "$PERSIST" -eq 1 ]; then
  g
  AB open "https://www.linkedin.com/in/max-petrusenko-40574b4a/recent-activity/reactions/" >/dev/null
  AB wait 5000 >/dev/null
  for s in 1 2 3; do AB eval '(() => { const m=document.querySelector("main"); if(m){m.scrollTop+=900;m.dispatchEvent(new Event("scroll"));} return "sc"; })()' >/dev/null; AB wait 1000 >/dev/null; done
  C1=$(AB eval "$CHECK_JS"); echo "check1|$C1"; case "$C1" in *HIT*) H=1;; esac
  if [ $H -eq 0 ]; then
    AB wait 12000 >/dev/null; AB reload >/dev/null; AB wait 4000 >/dev/null
    for s in 1 2; do AB eval '(() => { const m=document.querySelector("main"); if(m){m.scrollTop+=900;m.dispatchEvent(new Event("scroll"));} return "sc"; })()' >/dev/null; AB wait 900 >/dev/null; done
    C2=$(AB eval "$CHECK_JS"); echo "check2|$C2"; case "$C2" in *HIT*) H=1;; esac
    if [ $H -eq 0 ]; then
      AB wait 18000 >/dev/null; AB reload >/dev/null; AB wait 4000 >/dev/null
      for s in 1 2 3; do AB eval '(() => { const m=document.querySelector("main"); if(m){m.scrollTop+=900;m.dispatchEvent(new Event("scroll"));} return "sc"; })()' >/dev/null; AB wait 900 >/dev/null; done
      C3=$(AB eval "$CHECK_JS"); echo "check3|$C3"; case "$C3" in *HIT*) H=1;; esac
    fi
  fi
fi
[ $H -eq 1 ] && V=true
KEY="${NAME}: ${NEEDLE:0:60}"
echo "RESULT|id=$ID|PERSIST=$PERSIST|H=$H|V=$V"
echo "KEY|$KEY"
g
python3 ~/.hermes/scripts/linkedin_engage_context.py record likes --action like --url "$URL" --key "$KEY" --name "$NAME" --verified $V
printf '%s\t%s\t%s\t%s\n' "$(date +%H:%M:%S)" "$ID" "$V" "$KEY" >> runlog.tsv
AB back >/dev/null 2>&1; AB wait 2500 >/dev/null
HR=$(AB eval 'location.href')
case "$HR" in *"/feed"*) : ;; *) AB open "https://www.linkedin.com/feed/" >/dev/null; AB wait 3000 >/dev/null;; esac
ensure_recent2 >/dev/null 2>&1 || true; echo "AFTERBACK|$(AB eval "$SORT_TXT")"
echo "LIKE2_END $(date '+%H:%M:%S') $ID"
echo "DONE2 $ID"
