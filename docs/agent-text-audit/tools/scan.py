import sys, os, json, re, time, collections
days=60; cut=time.time()-days*86400
res=collections.defaultdict(lambda: collections.Counter())
meta=collections.Counter()
rx=re.compile(r'/skills/([^/\s"\\\']+)/([^\s"\\\']*)')
def addpath(p,kind_default=None):
    m=rx.search(p)
    if not m: return
    n,rest=m.group(1),m.group(2)
    res[n]['skillmd' if rest=='SKILL.md' else 'ref']+=1
    res[n]['sessions_touch']+=0
def walk(root):
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if not f.endswith('.jsonl'): continue
            p=os.path.join(dp,f)
            try:
                if os.path.getmtime(p)<cut: continue
            except OSError: continue
            meta['files']+=1
            codex='/sessions/' in p and '.codex' in p
            seen=set()
            try:
              with open(p,errors='replace') as fh:
                for line in fh:
                    if 'skills/' not in line and '"Skill"' not in line: continue
                    try: o=json.loads(line)
                    except Exception: continue
                    if codex:
                        pl=o.get('payload',{})
                        if pl.get('type') in ('function_call','local_shell_call','custom_tool_call'):
                            s=json.dumps(pl)
                            for m in rx.finditer(s):
                                n,rest=m.group(1),m.group(2)
                                res[n]['skillmd' if rest.startswith('SKILL.md') else 'ref']+=1; seen.add(n)
                        continue
                    c=(o.get('message') or {}).get('content')
                    if not isinstance(c,list): continue
                    for b in c:
                        if not isinstance(b,dict) or b.get('type')!='tool_use': continue
                        nm=b.get('name'); inp=b.get('input') or {}
                        if nm=='Skill':
                            sk=str(inp.get('skill','')).split(':')[-1]
                            res[sk]['invoke']+=1; seen.add(sk)
                        elif nm in ('Read',):
                            fp=inp.get('file_path','')
                            m=rx.search(fp)
                            if m:
                                n,rest=m.group(1),m.group(2)
                                res[n]['skillmd' if rest=='SKILL.md' else 'ref']+=1; seen.add(n)
                        elif nm=='Bash':
                            cmd=inp.get('command','')
                            for m in rx.finditer(cmd):
                                if re.search(r'\b(cat|head|sed|less|bat|tail)\b',cmd):
                                    n,rest=m.group(1),m.group(2)
                                    res[n]['skillmd' if rest=='SKILL.md' else 'ref']+=1; seen.add(n)
            except OSError: pass
            for n in seen: res[n]['sessions']+=1
for r in sys.argv[1:]:
    if os.path.isdir(r): walk(r)
out={k:dict(v) for k,v in res.items()}
out['__meta__']=dict(meta)
json.dump(out,sys.stdout)
