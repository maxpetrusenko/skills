#!/bin/bash
# usage: send_one.sh <profile_url> <token_for_invite_aria>
# v2: adds More-menu fallback (menu item "Connect") when no top-card invite link.
set -u
URL="$1"; TOKEN="$2"; AB="agent-browser --session li-p3 --cdp 9333"
$AB open "$URL" >/dev/null 2>&1; $AB wait 7000 >/dev/null 2>&1
CLICK=$($AB eval "(() => { const vis = el => { try { const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; } catch(e){ return false; } }; const cands=[...document.querySelectorAll('a, button')].filter(x => new RegExp('invite ${TOKEN}.* to connect', 'i').test(x.getAttribute('aria-label')||'')); const v=cands.filter(vis); const pick=v.find(x=>x.closest('main'))||v[0]||null; if(!pick) return 'NO_INVITE'; pick.click(); return 'CLICKED'; })()" 2>&1)
echo "click: $CLICK"
OK=0
case "$CLICK" in *CLICKED*) OK=1 ;; esac
if [ "$OK" = "0" ]; then
  M=$($AB eval "(() => { const vis = el => { try { const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; } catch(e){ return false; } }; const more=[...document.querySelectorAll('main button')].filter(vis).find(b=>((b.innerText||'').trim().toLowerCase()==='more')||/more actions/i.test(b.getAttribute('aria-label')||'')); if(!more) return 'NO_MORE'; more.click(); return 'MORE_CLICKED'; })()" 2>&1)
  echo "more: $M"
  $AB wait 1800 >/dev/null 2>&1
  MC=$($AB eval "(() => { const vis = el => { try { const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; } catch(e){ return false; } }; const all=[...document.querySelectorAll('button, a, [role=menuitem]')].filter(vis); let pick=all.find(x=> new RegExp('invite ${TOKEN}','i').test((x.getAttribute('aria-label')||'')+' '+(x.innerText||''))); if(!pick){ const dd=[...document.querySelectorAll('[role=menuitem], [class*=dropdown] button, [class*=dropdown] a, [class*=dropdown] [role=button]')].filter(vis); pick=dd.find(x=>(x.innerText||'').trim().toLowerCase()==='connect'); } if(!pick) return 'NO_CONNECT_ITEM'; pick.click(); return 'MENU_CONNECT_CLICKED'; })()" 2>&1)
  echo "menu connect: $MC"
  case "$MC" in *CLICKED*) OK=1 ;; *) ST=$($AB eval "(() => { const pend=[...document.querySelectorAll('a, button')].filter(x=>/pending, click to withdraw/i.test(x.getAttribute('aria-label')||'')).length; const msg=[...document.querySelectorAll('main a, main button')].filter(x=>((x.innerText||'').trim().toLowerCase()==='message')).length; const fol=[...document.querySelectorAll('main a, main button')].filter(x=>((x.innerText||'').trim().toLowerCase()==='follow')).length; return 'STATE pend=' + pend + ' msg=' + msg + ' follow=' + fol; })()" 2>&1); echo "state: $ST"; echo "RESULT: NO_CLICK"; exit 0 ;; esac
fi
$AB wait 3000 >/dev/null 2>&1
SOK=""
for i in 1 2 3; do
  S=$($AB eval "(() => { const sr=document.querySelector('#interop-outlet')?document.querySelector('#interop-outlet').shadowRoot:null; if(!sr) return 'no-sr'; const vb=[...sr.querySelectorAll('button')].filter(b=>/send without a note/i.test(b.innerText||'')).filter(b=>{const r=b.getBoundingClientRect();return r.width>0&&r.height>0;}); if(vb.length){ vb[0].click(); return 'SENT_CLICK'; } const txt=(sr.innerText||'').replace(/\s+/g,' ').slice(0,130); return 'waiting|'+txt; })()" 2>&1)
  echo "send try $i: $S"
  case "$S" in *SENT_CLICK*) SOK=1; break ;; esac
  $AB wait 2500 >/dev/null 2>&1
done
if [ -z "$SOK" ]; then echo "RESULT: NO_SEND_BUTTON"; exit 0; fi
$AB wait 5000 >/dev/null 2>&1
$AB open "$URL" >/dev/null 2>&1; $AB wait 7000 >/dev/null 2>&1
V=$($AB eval "(() => { const w=[...document.querySelectorAll('a, button')].filter(x=>/pending, click to withdraw/i.test(x.getAttribute('aria-label')||'')); const pend=w.length; const warn=(document.body.innerText.match(/(weekly invitation limit|unusual activity|restricted|try again later|too many invitations|unable to send)/i)||[])[0]||null; return (pend>0 && !warn) ? 'VERIFIED_OK' : 'VERIFY_FAIL pend=' + pend + ' warn=' + warn; })()" 2>&1)
echo "verify: $V"
