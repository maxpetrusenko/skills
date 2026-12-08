import json,os,glob,statistics,collections
E=os.path.dirname(os.path.abspath(__file__)); key=json.load(open(f'{E}/key.json'))
C1=json.load(open(E+'/../eval/key.json'))
rows=[]; opens=collections.defaultdict(lambda: collections.Counter())
allres=[(f,key) for f in glob.glob(f'{E}/results/*.json')]+[(f,C1) for f in glob.glob(E+'/../eval/results/*.json') if C1[json.load(open(f))['id']]['cond']=='C']
for f,kk in allres:
    r=json.load(open(f)); k=kk[r['id']]
    pr=r['probes']['passed']/max(1,r['probes']['total']); j=r['judge'] if r['judge'] is not None else 0
    rows.append(dict(id=r['id'],task=k['task'],cond=k['cond'],rep=k['rep'],valid=r['valid'],probe_rate=round(pr,3),judge=r['judge'],score=round(pr*6+j*0.4,2),turns=(r['result'] or {}).get('turns'),
      skill_invoked=bool(r['skill_calls']),skill_loaded=r.get('skill_loaded',bool(r['skill_calls'])),reads=[p for p in r['reads'] if '.claude/skills' in p]))
    for p in r['reads']:
        if '.claude/skills' in p: opens[k['cond']][p.split('.claude/skills/')[-1][:120]]+=1
    if r['skill_calls']: opens[k['cond']]['Skill:'+str(r['skill_calls'])]+=1
med={}
for t in {r['task'] for r in rows}:
    for c in 'ABC':
        v=[r['score'] for r in rows if r['task']==t and r['cond']==c and r['valid']]
        med[f'{t}/{c}']=dict(n=len(v),median=statistics.median(v) if v else None,scores=v)
rule={}
for t in {r['task'] for r in rows}:
    a,b,c=[med[f'{t}/{x}']['median'] for x in 'ABC']
    if None in (a,b,c): rule[t]='insufficient valid runs'; continue
    ab='A' if a>=b+2 else 'B'; win=a if ab=='A' else b
    rule[t]=dict(A_vs_B_winner=ab,winner_vs_C=('keep skill ('+ab+')') if win>=c+2 else 'C (delete skill text)')
json.dump(dict(rows=sorted(rows,key=lambda r:(r['task'],r['cond'],r['rep'])),medians=med,rule=rule,opens={c:dict(v) for c,v in opens.items()}),open(f'{E}/results.json','w'),indent=1)
print(json.dumps(rule,indent=1))
