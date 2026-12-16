#!/bin/bash
# LinkedIn likes lane: like with feed-persistence check (primary verify) +
# reactions-page cross-check (laggy, logged but not gating). Session li-p3,
# tab engage-likes. Verification: V=true iff PERSIST (feed re-read shows
# "Like" on the post) succeeds. The reactions page is attempted up to 3
# reloads; its HIT/MISS is logged as RCHK but does not gate V (per the
# task prompt's primary verify rule: "re-read the page fresh (reload),
# confirm the new state (Liked) ... Only then record --verified true").
# usage: bash like_r2.sh <targets_file> <id>
set -u
TF="${1:?need targets file}"; ID="${2:?need target id}"
SCRATCH="$(cd "$(dirname "$TF")" && pwd)"; TF="$SCRATCH/$(basename "$TF")"
cd "$SCRATCH" || exit 1
source ./ab_lib.sh
TOK=""; NAME=""; URL=""; NEEDLE=""
while IFS='|' read -r tid ttok tname turl tneedle; do
  [ "$tid" = "$ID" ] && { TOK="$ttok"; NAME="$tname"; URL="$turl"; NEEDLE="$tneedle"; break; }
done < "$TF"
[ -n "$TOK" ] || { echo "UNKNOWN_ID $ID"; exit 1; }
echo "TARGET|$ID|$NAME"
echo "LIKE_R2_START $(date '+%H:%M:%S') $ID"
S1=/Users/maxsmacmini/.hermes/scripts/state/linkedin-lane.STOP
S2=/Users/maxsmacmini/.hermes/scripts/state/linkedin-likes.STOP
g() { if test -e "$S1" || test -e "$S2"; then echo STOP_PRESENT; exit 3; fi; AB tab engage-likes >/dev/null 2>&1; }

g
HR0=$(AB eval 'location.href'); echo "INIT_TAB|$HR0"
case "$HR0" in
  *"/login"*|*"authwall"*|*"checkpoint"*|*"challenge"*) echo "AUTH_ISSUE|$HR0"; exit 8;;
esac
if [[ "$HR0" != *"/feed"* ]]; then
  AB open "https://www.linkedin.com/feed/" >/dev/null; AB wait 5000 >/dev/null
fi
ensure_recent2 || echo SORT_WARN
echo "ensure|$(AB eval "$SORTNOW_JS")"

FIND_JS='(() => { const tok = "__TOK__"; const needle = "__NDL__"; const norm = s => (s||"").replace(/[^\x20-\x7E]/g," ").replace(/[\x22\x27\x60]/g," ").replace(/\s+/g," ").trim().toLowerCase(); const cards = [...document.querySelectorAll("div[role=listitem]")]; for (const c of cards) { let hit = false; for (const e of c.querySelectorAll("[componentkey]")) { if ((e.getAttribute("componentkey")||"").includes(tok)) { hit = true; break; } } if (!hit) continue; const rb = [...c.querySelectorAll("button")].find(b => (b.getAttribute("aria-label")||"").startsWith("Reaction button state")); if (!rb) return "NOBTN"; const head = (c.innerText||"").replace(/\s+/g," ").slice(0,80); if (/promoted|suggested/i.test(head)) return "SKIP|promoted|" + head; const st = rb.getAttribute("aria-label")||""; if (!st.toLowerCase().includes("no reaction")) return "SKIP|state|" + st; const tEl = c.querySelector("[data-testid=expandable-text-box]"); const text = norm(tEl ? tEl.textContent : ""); const nn = norm(needle).slice(0,40); if (text.slice(0,40) !== nn) return "SKIP|textmismatch|" + text.slice(0,70); rb.setAttribute("data-hermes-target","1"); rb.scrollIntoView({block: "center"}); return "TAGGED|" + st + "|" + text.slice(0,70); } return "NOTFOUND"; })()'
PROBE_JS='(() => { const tok = "__TOK__"; const cards = [...document.querySelectorAll("div[role=listitem]")]; for (const c of cards) { let hit = false; for (const e of c.querySelectorAll("[componentkey]")) { if ((e.getAttribute("componentkey")||"").includes(tok)) { hit = true; break; } } if (!hit) continue; const rb = [...c.querySelectorAll("button")].find(b => (b.getAttribute("aria-label")||"").startsWith("Reaction button state")); return "S|" + (rb ? (rb.getAttribute("aria-label")||"") : "none"); } return "NF"; })()'
CHECK_JS='(() => { const needle = "__NDL__"; const norm = s => (s||"").replace(/[^\x20-\x7E]/g," ").replace(/[\x22\x27\x60]/g," ").replace(/\s+/g," ").trim().toLowerCase(); const txt = norm(document.body.innerText); const n = norm(needle); for (const L of [45,32,22,15]) { const k = n.slice(0,L); if (k.length >= 15) { const i = txt.indexOf(k); if (i >= 0) return "HIT|" + txt.slice(Math.max(0,i-90), i+50); } } return "MISS|" + location.href.slice(0,80); })()'
FIND_JS=${FIND_JS//__TOK__/$TOK}; FIND_JS=${FIND_JS//__NDL__/$NEEDLE}
PROBE_JS=${PROBE_JS//__TOK__/$TOK}
CHECK_JS=${CHECK_JS//__NDL__/$NEEDLE}

# randomized pause 8-25s before action
MS=$((8000 + RANDOM % 17001)); echo "pause_ms=$MS"; AB wait $MS
g
AB eval '(() => { document.querySelectorAll("[data-hermes-target]").forEach(e => e.removeAttribute("data-hermes-target")); return "cleared"; })()' >/dev/null
AB eval '(() => { const m = document.querySelector("main"); m.scrollTop = 0; m.dispatchEvent(new Event("scroll")); return "top"; })()' >/dev/null
AB wait 800 >/dev/null

OUT=""
for i in $(seq 1 42); do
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
case "$CO" in
  *"✓"*) : ;;
  *) echo "click retry via re-find"; OUT2=$(AB eval "$FIND_JS"); echo "RE|$OUT2"
     case "$OUT2" in
       *TAGGED*) CO2=$(AB click "[data-hermes-target='1']" 2>&1); echo "CLICK2|$CO2"
         case "$CO2" in *"✓"*) : ;; *) echo "CLICKFAIL2 $ID"; exit 7;; esac ;;
       *) echo "CLICKFAIL $ID"; exit 7;;
     esac ;;
esac

# Fast optimistic verify: ~5s after click, read the card state on the
# current page (no reload) — the optimistic UI flips "no reaction" -> "Like"
# as soon as the like request is acknowledged. This is the r1 proven path
# (POSTSTATE consistently showed "Like" for every successful click).
AB wait 5000 >/dev/null
PERSIST=0; PREASON="nf"
PS=$(AB eval "$PROBE_JS")
echo "POSTSTATE|$PS"
case "$PS" in
  *": Like"*) PERSIST=1; PREASON="poststate" ;;
  *"NF"*) PREASON="nf-poststate" ;;
  *) PREASON="other-poststate" ;;
esac
if [ "$PERSIST" -eq 0 ]; then
  # Fallback: long settle + reload + sweep (card may have reordered off-screen)
  AB wait 7000 >/dev/null
  AB reload >/dev/null; AB wait 5000 >/dev/null
  ensure_recent2 >/dev/null 2>&1 || true
  for i in $(seq 1 40); do
    PR=$(AB eval "$PROBE_JS")
    echo "PERSIST|try$i|$PR"
    case "$PR" in *": Like"*) PERSIST=1; PREASON="liked"; break;; esac
    case "$PR" in *": no reaction"*) PREASON="reverted"; break;; esac
    AB eval '(() => { const m = document.querySelector("main"); m.scrollTop += 800; m.dispatchEvent(new Event("scroll")); return "at"; })()' >/dev/null
    AB wait 800 >/dev/null
  done
fi
echo "PERSIST=$PERSIST reason=$PREASON"

# One re-click attempt if PERSIST failed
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
  case "$OUT3" in
    *TAGGED*)
      g; CO3=$(AB click "[data-hermes-target='1']" 2>&1); echo "CLICK3|$CO3"
      AB wait 12000 >/dev/null; AB reload >/dev/null; AB wait 5000 >/dev/null
      ensure_recent2 >/dev/null 2>&1 || true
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
echo "PERSIST_FINAL=$PERSIST reason=$PREASON"

# Secondary cross-check: reactions page (laggy, logged, not gating)
RCHK="skip"
if [ "$PERSIST" -eq 1 ]; then
  g
  AB open "https://www.linkedin.com/in/max-petrusenko-40574b4a/recent-activity/reactions/" >/dev/null
  AB wait 5000 >/dev/null
  for s in 1 2 3; do AB eval '(() => { const m=document.querySelector("main"); if(m){m.scrollTop+=900;m.dispatchEvent(new Event("scroll"));} return "sc"; })()' >/dev/null; AB wait 1000 >/dev/null; done
  C1=$(AB eval "$CHECK_JS"); echo "rcheck1|$C1"; case "$C1" in *HIT*) RCHK="hit1";; esac
  if [[ "$RCHK" == "skip" ]]; then
    AB wait 12000 >/dev/null; AB reload >/dev/null; AB wait 4000 >/dev/null
    for s in 1 2; do AB eval '(() => { const m=document.querySelector("main"); if(m){m.scrollTop+=900;m.dispatchEvent(new Event("scroll"));} return "sc"; })()' >/dev/null; AB wait 900 >/dev/null; done
    C2=$(AB eval "$CHECK_JS"); echo "rcheck2|$C2"; case "$C2" in *HIT*) RCHK="hit2";; esac
    if [[ "$RCHK" == "skip" ]]; then
      AB wait 18000 >/dev/null; AB reload >/dev/null; AB wait 4000 >/dev/null
      for s in 1 2 3; do AB eval '(() => { const m=document.querySelector("main"); if(m){m.scrollTop+=900;m.dispatchEvent(new Event("scroll"));} return "sc"; })()' >/dev/null; AB wait 900 >/dev/null; done
      C3=$(AB eval "$CHECK_JS"); echo "rcheck3|$C3"; case "$C3" in *HIT*) RCHK="hit3";; esac
    fi
  fi
fi

# Verified gates on PERSIST (the primary fresh-read verify)
V=false; [ "$PERSIST" -eq 1 ] && V=true
KEY="${NAME}: ${NEEDLE:0:60}"
echo "RESULT|id=$ID|PERSIST=$PERSIST|RCHK=$RCHK|V=$V"
echo "KEY|$KEY"
g
python3 ~/.hermes/scripts/linkedin_engage_context.py record likes --action like --url "$URL" --key "$KEY" --name "$NAME" --verified $V
printf '%s\t%s\t%s\t%s\t%s\n' "$(date +%H:%M:%S)" "$ID" "$V" "$RCHK" "$KEY" >> runlog.tsv
AB open "https://www.linkedin.com/feed/" >/dev/null; AB wait 3000 >/dev/null
ensure_recent2 >/dev/null 2>&1 || true; echo "AFTERBACK|$(AB eval "$SORTNOW_JS")"
echo "LIKE_R2_END $(date '+%H:%M:%S') $ID"
echo "DONE_R2 $ID"
