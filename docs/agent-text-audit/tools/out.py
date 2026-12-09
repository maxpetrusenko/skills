import json,csv,collections,os,sys
W=sys.argv[1]; D=os.path.join(W,'docs/agent-text-audit'); os.makedirs(D,exist_ok=True)
inv=json.load(open('inv.json')); rows=inv['rows']
use={'pro':json.load(open('pro.json')),'mini':json.load(open('mini.json'))}
for u in use.values(): u.pop('__meta__')
J,E,R='JUDGMENT','ENFORCEABLE','RESTATES'
manual=dict(zip("composio-skills cloudflare vueuse-functions vue-debug-guides azure-prepare typescript-e2e-testing nestjs-best-practices ai-elements mcp-apps-builder swift-concurrency resend reka-ui microsoft-foundry writing-clearly-and-concisely vercel-react-best-practices react-native-best-practices shadcn-ui vercel-react-native-skills tsdown elysiajs document-skills sandbox-agent kubernetes-specialist react-dev turborepo baoyu-slide-deck vue-best-practices swiftui-expert-skill baoyu-comic remotion-best-practices nblm nuxt research bizops plugin-authoring humanizer explainer-visuals post-media visual-studio agent-teams-exec frontend-design ui-ux-pro-max".split(),
 [R,R,R,R,E,J,E,R,R,E,R,R,R,J,E,E,R,E,R,R,R,R,J,J,R,J,E,J,J,R,J,R, J,J,R,J,J,E,J,E,J,R]))
out=[]
for r in rows:
    n=r['skill']; c=collections.Counter()
    for m,u in use.items():
        for names in {n,r['fm_name']}:
            if names in u:
                for k in('invoke','skillmd','ref','sessions'): c[m+'_'+k]+=u[names].get(k,0)
    # avoid double-count if fm_name==n handled by set
    inv_=c['pro_invoke']+c['mini_invoke']; sm=c['pro_skillmd']+c['mini_skillmd']; rf=c['pro_ref']+c['mini_ref']
    tot=inv_+sm+rf; cls='NEVER-USED' if tot==0 else 'RARE' if tot<3 else 'USED'
    big=manual.get(n)
    if not big and n.endswith('-automation'): big=R+'*'
    r2=dict(skill=n,class_usage=cls,invocations=inv_,skillmd_reads=sm,ref_reads=rf,sessions=c['pro_sessions']+c['mini_sessions'],
      skill_md_bytes=r['skill_md_bytes'],ref_md_bytes=r['ref_md_bytes'],other_md_bytes=r['other_md_bytes'],script_bytes=r['script_bytes'],
      total_agent_bytes=r['total_agent_bytes'],content_class=big or 'UNREVIEWED',fm=r['fm_ok'],missing_paths=r['nmissing'])
    out.append(r2)
f=list(out[0].keys())
with open(os.path.join(D,'open-rate.csv'),'w',newline='') as fh:
    w=csv.DictWriter(fh,f); w.writeheader(); w.writerows(sorted(out,key=lambda x:-x['total_agent_bytes']))
byc=collections.defaultdict(lambda:[0,0,0])
for o in out:
    b=byc[o['class_usage']]; b[0]+=1; b[1]+=o['total_agent_bytes']; b[2]+=o['skill_md_bytes']
cc=collections.defaultdict(lambda:[0,0])
for o in out:
    if o['content_class']!='UNREVIEWED' or o['class_usage']=='USED':
        cc[o['content_class']][0]+=1; cc[o['content_class']][1]+=o['total_agent_bytes']
nev=sorted([o for o in out if o['class_usage']=='NEVER-USED'],key=lambda x:-x['total_agent_bytes'])
used=[o for o in out if o['class_usage']!='NEVER-USED']
miss=[(r['skill'],r['nmissing'],r['missing_paths']) for r in rows if r['nmissing']]
bad=[(r['skill'],r['fm_ok']) for r in rows if r['fm_ok']!='ok']
auto=sum(1 for o in out if o['skill'].endswith('-automation'))
autob=sum(o['total_agent_bytes'] for o in out if o['skill'].endswith('-automation'))
tb=sum(o['total_agent_bytes'] for o in out)
L=[]
L+=["# Agent-text inventory (phase 1)","",f"Base: `pre-agent-text-audit-2026-12-07` (origin/main 45f86ef). Date 2026-12-07. Scope: `skills/*` (1359 dirs, 1355 with SKILL.md at top level; bundles `composio-skills`, `document-skills`, `connect-apps-plugin` have no top-level SKILL.md). Agent text = `*.md`/`*.mdc` under each skill dir; scripts counted separately.","",
f"Total agent-text bytes: {tb:,} (SKILL.md alone: {sum(o['skill_md_bytes'] for o in out):,}; reference/other md: {tb-sum(o['skill_md_bytes'] for o in out):,}). Root AGENTS.md and CLAUDE.md are goal/notes prose, not skill text.","",
"## Usage window","60 days of Claude Code transcripts (`~/.claude/projects/**/*.jsonl`) on pro (2435 files) and mini (5087 files, incl. `~/.codex/sessions`; pro codex dir absent or empty). Counted: `Skill` tool_use invocations, `Read` tool_use of `/skills/<name>/SKILL.md` (skillmd) and of other files under `/skills/<name>/` (ref), and Bash cat/head/sed on those paths. Matching is by directory name. Script: `scripts` not committed (scratch). Caveat: transcripts see the INSTALLED copies in `~/.claude/skills`, `~/.hermes/skills` etc., not this repo's copy; for 6 of 10 hit skills the installed copy differs from the repo (repo is stale or a different fork). Usage of a name is a proxy for the repo copy.","",
"## Usage class (NEVER-USED 0 uses; RARE 1-2; USED >=3, uses = invocations + SKILL.md reads + reference reads)","","| class | skills | agent-text bytes | SKILL.md bytes |","|---|---|---|---|"]
for k in ('USED','RARE','NEVER-USED'): L.append(f"| {k} | {byc[k][0]} | {byc[k][1]:,} | {byc[k][2]:,} |")
L+=["","## Content class (top 30 by bytes + every non-never-used skill; manual judgment from SKILL.md heads and size, not full reads)","","| class | skills | bytes |","|---|---|---|"]
for k,v in sorted(cc.items()): L.append(f"| {k} | {v[0]} | {v[1]:,} |")
L+=[f"","`RESTATES*` = heuristic only: {auto} `*-automation` skills ({autob:,} bytes) are thin Composio toolkit wrappers; tool schemas come from the toolkit at runtime, not unreviewed per skill. Remaining skills are UNREVIEWED (not in top 30, never used).","",
"Class rationale: RESTATES = vendor/library docs the model or the library's own docs already hold (cloudflare, vueuse, reka-ui, resend, tsdown, elysiajs, shadcn-ui...). ENFORCEABLE = best-practice rule lists a linter/compiler/script can check (vercel-react-*, nestjs, react-native, vue-best-practices, azure-prepare; agent-teams-exec is already enforced by the fleet scheduler hook; post-media bin). JUDGMENT = taste/workflow guidance (humanizer, research, bizops, explainer-visuals, visual-studio).","",
"## Used or rare skills in this repo","","| skill | uses (inv/skillmd/ref) | sessions | bytes | content class |","|---|---|---|---|---|"]
for o in sorted(used,key=lambda x:-(x['invocations']+x['skillmd_reads']+x['ref_reads'])): L.append(f"| {o['skill']} | {o['invocations']}/{o['skillmd_reads']}/{o['ref_reads']} | {o['sessions']} | {o['total_agent_bytes']:,} | {o['content_class']} |")
L+=["","Most-used skills in the transcripts (johto-task-flow, human-typing, earshot, sign-in, unslop, ci-watch, mercor-gui-driving, ...) are NOT in this repo: they live in `~/.claude/skills` or the manager repo. This repo is a catalog; effectively 10 of 1359 skills show any use.","",
"## Top 30 never-used by bytes","","| skill | bytes | content class |","|---|---|---|"]
for o in nev[:30]: L.append(f"| {o['skill']} | {o['total_agent_bytes']:,} | {o['content_class']} |")
L+=["","## Duplicates and near-duplicates","",f"- Same frontmatter name: {len(inv['dupname'])}. Byte-identical bodies: {len(inv['exact'])}.","- Near-duplicates (4-gram Jaccard >= 0.8): "+'; '.join(f"`{a}` ~ `{b}` ({j})" for a,b,j in inv['near']),"- No vendored gstack copy exists in this repo.","- `anthropic_administrator-automation` vs `anthropic-administrator-automation` are name-twins (underscore vs hyphen), different bytes.","",
"## Broken references (paths in SKILL.md that do not exist in the skill dir)","",f"{len(miss)} skills. Top by count:",""]
for n,c,p in sorted(miss,key=lambda x:-x[1])[:25]: L.append(f"- `{n}`: {c} missing ({p})")
L+=["","## Frontmatter","",f"{len(rows)-len(bad)} ok; problems: "+(', '.join(f'`{n}` ({s})' for n,s in bad) if bad else 'none')+".",""]
open(os.path.join(D,'inventory.md'),'w').write('\n'.join(L))
print({k:v for k,v in byc.items()}); print(dict(cc)); print([(o['skill'],o['total_agent_bytes']) for o in nev[:8]]); print(len(miss),bad,auto,autob,tb)
