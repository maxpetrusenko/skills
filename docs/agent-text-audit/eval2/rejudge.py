import json,os,re,subprocess,sys
S=os.path.expanduser("~/agent-text-audit/skills"); rid=sys.argv[1]; ev=sys.argv[2]
key=json.load(open(f"{S}/{ev}/key.json")); task=key[rid]["task"]
wt=f"{S}/wt/{rid}"
subprocess.run(["git","-C",wt,"add","-A"])
diff=subprocess.run(["git","-C",wt,"diff","--cached","HEAD","--no-color"],capture_output=True,text=True).stdout[:60000]
rub=open(f"{S}/eval2/rubrics/{task}.txt").read()
jp=f"Grade this change against the rubric. Reply with ONLY one integer from 0 to 10 on the last line of your reply.\n\nRUBRIC\n{rub}\nDIFF\n{diff}\n"
env=dict(os.environ); env["PATH"]="/opt/homebrew/bin:/usr/local/bin:"+os.path.expanduser("~/.local/bin")+":"+env["PATH"]
os.makedirs(f"{S}/eval2/rejudge",exist_ok=True)
sc=None; raw=""
for _ in range(2):
    r=subprocess.run(["claude","-p",jp,"--model","haiku","--setting-sources","project,local","--max-turns","1"],capture_output=True,text=True,timeout=300,cwd="/tmp",env=env,stdin=subprocess.DEVNULL)
    raw=r.stdout; lines=[l.strip() for l in raw.strip().splitlines() if l.strip()]
    if lines and re.fullmatch(r"(10|[0-9])",lines[-1]): sc=int(lines[-1]); break
json.dump({"id":rid,"judge_last_line":sc,"raw":raw[-300:]},open(f"{S}/eval2/rejudge/{rid}.json","w"))
