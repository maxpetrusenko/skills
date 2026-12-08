import json,glob,os,statistics
E=os.path.dirname(os.path.abspath(__file__)); key=json.load(open(E+'/key.json'))
fr={r['id']:r for r in json.load(open(E+'/../eval2/final_rows.json'))}
rows=[]
for f in glob.glob(E+'/results/*.json'):
    r=json.load(open(f)); k=key[r['id']]; P=r['probes']; pr=P['passed']/P['total']; j=r['judge']
    rows.append(dict(id=r['id'],cond=k['cond'],rep=k['rep'],probes='%d/%d'%(P['passed'],P['total']),judge=j,score=None if j is None else round(pr*6+j*0.4,2),loaded=r['skill_loaded'],skill_err=r['skill_err'],valid=r['valid']))
for rid,r in fr.items():
    if r['task']=='humanizer' and r['cond']=='C': rows.append(dict(id=rid,cond='C',rep=r['rep'],probes=r['probe'],judge=r['judge'],score=r['score'],loaded=None,skill_err=None,valid=True))
med={c:statistics.median([r['score'] for r in rows if r['cond']==c and r['score'] is not None]) for c in 'ABC'}
load={c:sum(1 for r in rows if r['cond']==c and r['loaded']) for c in 'AB'}
a,b,c=med['A'],med['B'],med['C']
ab='A' if a>=b+2 else 'B'; win=a if ab=='A' else b
out=dict(rows=sorted(rows,key=lambda r:(r['cond'],r['rep'])),medians=med,load=load,ab=ab,keep_vs_C=win>=c+2,tested=load['A']==3)
json.dump(out,open(E+'/results.json','w'),indent=1); print(json.dumps({k:v for k,v in out.items() if k!='rows'}))
