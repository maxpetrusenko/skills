#!/bin/bash
# LinkedIn likes lane: like by TEXT match (survives feed re-keys/churn).
# usage: bash like_text.sh <targets_file> <id>
# targets line: id|token|name|url|needle   (token ignored)
# Stays in the feed between actions (no navigation) to limit content churn.
set -u
TF="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; ID="${2:?need target id}"
cd "$(dirname "$TF")" || exit 1
source ./ab_lib.sh
NAME=""; URL=""; NEEDLE=""
while IFS='|' read -r tid ttok tname turl tneedle; do
  [ "$tid" = "$ID" ] && { NAME="$tname"; URL="$turl"; NEEDLE="$tneedle"; break; }
done < "$TF"
[ -n "$NEEDLE" ] || { echo "UNKNOWN_ID $ID"; exit 1; }
echo "TARGET|$ID|$NAME"

normjs='const norm = s => (s||"").replace(/[^\x20-\x7E]/g," ").replace(/[\x22\x27\x60]/g," ").replace(/\s+/g," ").trim().toLowerCase();'
FIND_JS="(() => { $normjs const nn = norm(\"__NDL__\").slice(0,40); const cards=[...document.querySelectorAll(\"div[role=listitem]\")]; for (const c of cards) { const tEl=c.querySelector(\"[data-testid=expandable-text-box]\"); const text=norm(tEl?tEl.textContent:\"\"); if (text.slice(0,40)!==nn) continue; const head=(c.innerText||\"\").replace(/\\s+/g,\" \").slice(0,90); if (/promoted|suggested/i.test(head)) return \"SKIP|promoted\"; const rb=[...c.querySelectorAll(\"button\")].find(b=>(b.getAttribute(\"aria-label\")||\"\").startsWith(\"Reaction button state\")); if(!rb) return \"SKIP|nobtn\"; const st=rb.getAttribute(\"aria-label\")||\"\"; if(!st.toLowerCase().includes(\"no reaction\")) return \"SKIP|state|\"+st; rb.setAttribute(\"data-hermes-target\",\"1\"); rb.scrollIntoView({block:\"center\"}); return \"TAGGED|\"+st; } return \"NOTFOUND\"; })()"
PROBE_JS="(() => { $normjs const nn = norm(\"__NDL__\").slice(0,40); const cards=[...document.querySelectorAll(\"div[role=listitem]\")]; for (const c of cards) { const tEl=c.querySelector(\"[data-testid=expandable-text-box]\"); const text=norm(tEl?tEl.textContent:\"\"); if (text.slice(0,40)!==nn) continue; const rb=[...c.querySelectorAll(\"button\")].find(b=>(b.getAttribute(\"aria-label\")||\"\").startsWith(\"Reaction button state\")); return \"S|\"+(rb?(rb.getAttribute(\"aria-label\")||\"\"):\"none\"); } return \"NF\"; })()"
export FIND_JS PROBE_JS
FIND_JS=$(python3 - "$FIND_JS" "$NEEDLE" <<'PY'
import sys
print(sys.argv[1].replace("__NDL__", sys.argv[2].replace('\\','\\\\').replace('"','\\"')))
PY
)
PROBE_JS=$(python3 - "$PROBE_JS" "$NEEDLE" <<'PY'
import sys
print(sys.argv[1].replace("__NDL__", sys.argv[2].replace('\\','\\\\').replace('"','\\"')))
PY
)

g() { stop_check >/dev/null 2>&1 || { echo STOP_PRESENT; exit 3; }; AB tab engage-likes >/dev/null 2>&1; }
top() { AB eval '(() => { const m=document.querySelector("main"); m.scrollTop=0; m.dispatchEvent(new Event("scroll")); return "top"; })()' >/dev/null; AB wait 900 >/dev/null; }
down() { AB eval '(() => { const m=document.querySelector("main"); m.scrollTop+=850; m.dispatchEvent(new Event("scroll")); return "sc"; })()' >/dev/null; AB wait 800 >/dev/null; }

g
HR=$(AB eval 'location.href')
case "$HR" in *"/login"*|*authwall*|*checkpoint*|*challenge*) echo "AUTH_ISSUE|$HR"; exit 8;; esac
case "$HR" in *"/feed"*) : ;; *) AB open "https://www.linkedin.com/feed/" >/dev/null; AB wait 5000 >/dev/null;; esac
ensure_recent2 >/dev/null || echo SORT_WARN
echo "sort=$(AB eval "$SORTNOW_JS")"

MS=$((8000 + RANDOM % 17001)); echo "pause_ms=$MS"; AB wait $MS >/dev/null
g
AB eval '(() => { document.querySelectorAll("[data-hermes-target]").forEach(e=>e.removeAttribute("data-hermes-target")); return "c"; })()' >/dev/null
top

OUT=""
for i in $(seq 1 45); do
  OUT=$(AB eval "$FIND_JS")
  case "$OUT" in *TAGGED*) echo "FIND|try$i|$OUT"; break;; esac
  case "$OUT" in *SKIP*) echo "ABORT_SKIP|$OUT"; exit 5;; esac
  down
done
case "$OUT" in *TAGGED*) : ;; *) echo "ABORT_NOTFOUND $ID"; exit 4;; esac

g
CO=$(AB click "[data-hermes-target='1']" 2>&1); echo "CLICK|$CO"
case "$CO" in
  *"✓"*) : ;;
  *) echo "retry find+click"; OUT2=$(AB eval "$FIND_JS"); case "$OUT2" in *TAGGED*) CO2=$(AB click "[data-hermes-target='1']" 2>&1); echo "CLICK2|$CO2"; case "$CO2" in *"✓"*) : ;; *) echo "CLICKFAIL2 $ID"; exit 7;; esac;; *) echo "CLICKFAIL $ID"; exit 7;; esac ;;
esac

AB wait 5000 >/dev/null
PERSIST=0; PREASON=nf
PS=$(AB eval "$PROBE_JS"); echo "POSTSTATE|$PS"
case "$PS" in
  *": Like"*) PERSIST=1; PREASON=poststate ;;
  *NF*) PREASON=nf ;;
  *) PREASON=other ;;
esac
if [ "$PERSIST" -eq 0 ]; then
  # card may have scrolled out of view: scroll up/down to re-locate
  top
  for i in $(seq 1 45); do
    PR=$(AB eval "$PROBE_JS")
    case "$PR" in *": Like"*) PERSIST=1; PREASON=relocate; echo "RELOC|try$i|$PR"; break;; esac
    case "$PR" in *": no reaction"*) PREASON=reverted; echo "RELOC|try$i|$PR"; break;; esac
    down
  done
fi
echo "PERSIST_FINAL=$PERSIST reason=$PREASON"
V=false; [ "$PERSIST" -eq 1 ] && V=true
KEY="${NAME}: ${NEEDLE:0:60}"
echo "KEY|$KEY"
python3 ~/.hermes/scripts/linkedin_engage_context.py record likes --action like --url "$URL" --key "$KEY" --name "$NAME" --verified $V
printf '%s\t%s\t%s\t%s\n' "$(date +%H:%M:%S)" "$ID" "$V" "$KEY" >> runlog_text.tsv
echo "DONE $ID"
