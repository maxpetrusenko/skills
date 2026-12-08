import json,os,subprocess,sys,re,shutil
E=os.path.dirname(os.path.abspath(__file__)); S=os.path.dirname(E)
rid=sys.argv[1]; k=json.load(open(f'{E}/key.json'))[rid]; task,cond=k['task'],k['cond']
os.makedirs(f'{E}/runs',exist_ok=True); os.makedirs(f'{E}/results',exist_ok=True)
wt=f'{S}/wt/{rid}'
if os.path.exists(wt): shutil.rmtree(wt)
subprocess.check_call(['git','clone','-q','-b','cond'+cond,f'{E}/base/{task}',wt])
subprocess.check_call(['git','-C',wt,'config','user.email','a@b.c']); subprocess.check_call(['git','-C',wt,'config','user.name','audit'])
prompt='DIRECT_MAIN '+open(f'{E}/prompts/{task}.txt').read().strip()
env=dict(os.environ,PARENT_WORK_MODE='off'); env['PATH']='/opt/homebrew/bin:/usr/local/bin:'+os.path.expanduser('~/.local/bin')+':'+env['PATH']
cmd=['claude','-p',prompt,'--model','sonnet','--output-format','stream-json','--verbose','--max-turns','60','--setting-sources','project,local',
 '--permission-mode','acceptEdits','--allowedTools','Bash(python:*)','Bash(python3:*)','Bash(node:*)','Bash(npx:*)','Bash(git diff:*)','Bash(git status:*)','Read','Edit','Write','Grep','Glob']
out=f'{E}/runs/{rid}.jsonl'
try:
    with open(out,'w') as fh: p=subprocess.run(cmd,cwd=wt,env=env,stdout=fh,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL,timeout=1500)
    rc=p.returncode
except subprocess.TimeoutExpired: rc='timeout'
init_skills=None; reads=[]; skill_calls=[]; result=None
for l in open(out,errors='replace'):
    try: o=json.loads(l)
    except Exception: continue
    if o.get('type')=='system' and o.get('subtype')=='init': init_skills=o.get('skills')
    if o.get('type')=='result': result={'is_error':o.get('is_error'),'turns':o.get('num_turns'),'cost':o.get('total_cost_usd')}
    c=(o.get('message') or {}).get('content')
    if o.get('type')=='assistant' and isinstance(c,list):
        for b in c:
            if b.get('type')!='tool_use': continue
            i=b.get('input') or {}
            if b['name']=='Read': reads.append(i.get('file_path',''))
            elif b['name']=='Skill': skill_calls.append(i.get('skill'))
            elif b['name']=='Bash' and '.claude/skills' in i.get('command',''): reads.append('bash:'+i['command'][:200])
present=bool(init_skills) and task in init_skills
valid = (present if cond in 'AB' else (init_skills is not None and not present))
pr=subprocess.run(['python3','-I',f'{E}/probes/{task}.py',wt],capture_output=True,text=True)
try: pj=json.loads(pr.stdout.strip().splitlines()[-1])
except Exception: pj={'passed':0,'total':1,'detail':{}}
subprocess.run(['git','-C',wt,'add','-A'],check=False)
diff=subprocess.run(['git','-C',wt,'diff','--cached','HEAD','--no-color'],capture_output=True,text=True).stdout[:60000]
rub=open(f'{E}/rubrics/{task}.txt').read()
jp=f"Grade this change against the rubric. Reply with ONLY one integer from 0 to 10.\n\nRUBRIC\n{rub}\nDIFF\n{diff}\n"
jt=''
jdir=f'{E}/judge_tmp/{rid}'; os.makedirs(jdir,exist_ok=True)
# codex exec fails on mini (codex 0.132 model-list decode error), so the judge is claude haiku for every run
m=None; jsrc='haiku'
if True:
    jsrc='haiku'
    try:
        r=subprocess.run(['claude','-p',jp,'--model','haiku','--setting-sources','project,local','--max-turns','1'],capture_output=True,text=True,timeout=300,cwd=jdir,env=env,stdin=subprocess.DEVNULL)
        m=re.search(r'\b(10|[0-9])\b',r.stdout)
    except Exception: pass
score=int(m.group(1)) if m else None
loaded=bool(skill_calls) or any(r.endswith('/SKILL.md') for r in reads)
json.dump(dict(skill_loaded=loaded,id=rid,rc=rc,valid=valid,init_skills_has_task=present,probes=pj,judge=score,judge_src=jsrc,reads=reads,skill_calls=skill_calls,result=result),open(f'{E}/results/{rid}.json','w'))
