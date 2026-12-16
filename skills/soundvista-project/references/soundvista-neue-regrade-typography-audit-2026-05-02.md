# SoundVista Neue Regrade typography audit — 2026-05-02

Context: Max asked to make typography consistent with the requirement: Neue Regrade everywhere.

Useful workflow:

1. Start with a source scan, not visual guessing:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista
rg -n "Neue|Regrade|font-family|fontFamily|@font-face|Inter|Roboto|Arial|Avenir|Helvetica|SFMono|Menlo|Monaco|Consolas|monospace|system-ui|-apple-system|Segoe UI" src
```

2. Normalize tokens first:
- `src/assets/styles/_tokens.scss`: `$sv-font-body` should alias `$sv-font-display`, not `Inter`.
- `src/assets/styles/variable.scss`: keep `@font-face` coverage for Neue Regrade normal weights and add italic weights when italic styles exist in the app.

3. Replace hardcoded family declarations in components with the shared `$neue` token. Offenders found in this pass included social controls, empty states, memory clip, wallet address, and modal global rules.

4. Remove browser/code fallbacks that visibly violate the requirement:
- `src/index.css` body should not include `Avenir Next` / `Helvetica Neue` fallback stack when auditing strict requirement compliance.
- `code` should not use monospace if the requirement is all-visible typography as Neue Regrade.

5. Verify with both source and runtime audits:

```bash
python - <<'PY'
from pathlib import Path
import re
root=Path('src')
viol=[]
for p in root.rglob('*'):
    if p.suffix.lower() not in {'.scss','.css','.js','.jsx','.ts','.tsx'}: continue
    for i,line in enumerate(p.read_text(encoding='utf-8', errors='ignore').splitlines(),1):
        if re.search(r'fontFamily\s*[:=]|font-family\s*:|\$sv-font-body\s*:', line, re.I):
            low=line.lower()
            ok = any(x in low for x in ['$neue', '$sv-font-display', '$sv-font-body', 'inherit']) or ('index.css' in str(p) and 'neue regrade' in low) or ('variable.scss' in str(p) and 'neue regrade' in low)
            if not ok: viol.append((p, i, line.strip()))
        if re.search(r"['\"]Inter['\"]|\bRoboto\b|\bArial\b|\bAvenir\b|\bHelvetica\b|SFMono|Menlo|Monaco|Consolas|monospace|system-ui|-apple-system|BlinkMacSystemFont|Segoe UI", line):
            viol.append((p, i, line.strip()))
print('source typography violations', len(viol))
for p,i,line in viol: print(f'{p}:{i}: {line}')
PY
npm run build
```

Browser runtime check on a served build:

```js
(()=>{
  const nodes=[...document.querySelectorAll('body, body *')].filter(el=>{
    const cs=getComputedStyle(el); const r=el.getBoundingClientRect();
    return cs.display!=='none' && cs.visibility!=='hidden' && r.width>0 && r.height>0;
  });
  const groups={}; const offenders=[];
  for (const el of nodes){
    const f=getComputedStyle(el).fontFamily;
    (groups[f] ||= 0); groups[f]++;
    if(!/neue regrade/i.test(f)) offenders.push({tag:el.tagName, cls:String(el.className), text:(el.innerText||el.value||'').slice(0,60), font:f});
  }
  return {url:location.href,count:nodes.length,groups,offenders};
})()
```

Pitfalls:
- `rg Inter` has false positives from words like `IntersectionObserver` and minified/vendor code; audit actual `font-family` / `fontFamily` declarations separately.
- CRA `npm start` can be slow/noisy with Sass warnings; `npm run build` plus `npx serve -s build -l <port>` is a cleaner typography verification lane.
- Runtime routes behind auth may redirect to `/signin`; still verify at least visible public routes unless the requested screen requires auth/dev bypass.
