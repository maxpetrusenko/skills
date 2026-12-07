import os, re, json, hashlib, csv, sys, collections
R=sys.argv[1]; S=os.path.join(R,'skills')
def fm(txt):
    m=re.match(r'---\s*\n(.*?)\n---',txt,re.S)
    if not m: return None
    d={}
    for l in m.group(1).split('\n'):
        k=re.match(r'^(name|description):\s*(.*)$',l)
        if k: d[k.group(1)]=k.group(2).strip().strip('"\'')
    return d
def body(t):
    return re.sub(r'^---.*?\n---','',t,count=1,flags=re.S)
def shingles(t):
    w=re.findall(r'\w+',t.lower()); 
    return {hash(' '.join(w[i:i+4])) for i in range(max(1,len(w)-3))}
rows=[]; sk={}
pathrx=re.compile(r'(?<![\w/.-])((?:references?|scripts|assets|templates|examples|rules|agents)/[\w./-]+\.\w+)')
for n in sorted(os.listdir(S)):
    d=os.path.join(S,n)
    if not os.path.isdir(d): continue
    skm=os.path.join(d,'SKILL.md')
    r=dict(skill=n,has_skill_md=os.path.exists(skm),skill_md_bytes=0,ref_md_bytes=0,other_md_bytes=0,script_bytes=0,other_bytes=0,files=0,fm_ok='',fm_name='',missing_paths='',nmissing=0)
    txt=''
    for dp,dn,fn in os.walk(d):
        for f in fn:
            p=os.path.join(dp,f); 
            if os.path.islink(p) and not os.path.exists(p): continue
            b=os.path.getsize(p); r['files']+=1; rel=os.path.relpath(p,d)
            if rel=='SKILL.md': r['skill_md_bytes']=b
            elif f.endswith(('.md','.mdc')):
                if rel.startswith(('references','reference')): r['ref_md_bytes']+=b
                else: r['other_md_bytes']+=b
            elif rel.startswith('scripts') or f.endswith(('.py','.sh','.js','.ts')): r['script_bytes']+=b
            else: r['other_bytes']+=b
    if r['has_skill_md']:
        txt=open(skm,errors='replace').read()
        f=fm(txt)
        if f is None: r['fm_ok']='no_frontmatter'
        else:
            miss=[k for k in('name','description') if not f.get(k)]
            r['fm_ok']='ok' if not miss else 'missing_'+'+'.join(miss)
            r['fm_name']=f.get('name','')
        ms=[]
        for m in set(pathrx.findall(txt)):
            if any(c in m for c in '<>*{}$'): continue
            if not os.path.exists(os.path.join(d,m)): ms.append(m)
        r['nmissing']=len(ms); r['missing_paths']=';'.join(sorted(ms)[:8])
        sk[n]=(txt,f)
    else: r['fm_ok']='no_skill_md'
    r['total_agent_bytes']=r['skill_md_bytes']+r['ref_md_bytes']+r['other_md_bytes']
    rows.append(r)
# duplicates
names=collections.defaultdict(list)
for n,(t,f) in sk.items():
    names[(f or {}).get('name') or n].append(n)
dupname={k:v for k,v in names.items() if len(v)>1}
hs=collections.defaultdict(list)
for n,(t,f) in sk.items(): hs[hashlib.md5(body(t).strip().encode()).hexdigest()].append(n)
exact=[v for v in hs.values() if len(v)>1]
# near dup via minhash-free: shingle sets, inverted index candidate pairs
sh={n:shingles(body(t)) for n,(t,f) in sk.items() if len(body(t))>400}
K=64
mh={n:sorted(s)[:K] for n,s in sh.items()}  # bottom-k sketch
idx=collections.defaultdict(list)
for n,s in mh.items():
    for h in s[:16]: idx[h].append(n)
cand=collections.Counter()
for h,ns in idx.items():
    if len(ns)>60: continue
    for i in range(len(ns)):
        for j in range(i+1,len(ns)): cand[(ns[i],ns[j])]+=1
near=[]
for (a,b),c in cand.items():
    A,B=sh[a],sh[b]; j=len(A&B)/len(A|B)
    if j>=0.8: near.append((a,b,round(j,3)))
json.dump(dict(rows=rows,dupname=dupname,exact=exact,near=near),open('inv.json','w'))
print(len(rows),len(dupname),len(exact),len(near))
