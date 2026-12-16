#!/usr/bin/env python3
"""Internal-argument consistency gate for Medium articles.

Usage: python3 medium-consistency-gate.py <article.md>
Exit 0 = PASS; exit 1 = FAIL. Stdlib only. An optional OpenAI-compatible
judge is enabled with MEDIUM_LLM_BASE_URL, MEDIUM_LLM_KEY (or OPENAI_API_KEY),
and MEDIUM_LLM_MODEL.
"""
import json, os, re, sys, urllib.request

HEDGE = re.compile(r"\b(?:less clear than the headline suggests|murkier|more complicated than|to be fair|in fairness|the evidence is mixed|caveat|however|though|but this|not so simple|unclear)\b", re.I)
NEG = re.compile(r"\b(?:did the opposite|failed|backfired|backfire|undercut|contradict(?:ed|s)?|collapsed|hurt|made things worse|didn't work|did not work)\b", re.I)
POS = re.compile(r"\b(?:worked|succeeded|improved|increased|reduced|helped|proved|shows? that|demonstrat(?:es?|ed)|caused|drives?|works)\b", re.I)
NUM = re.compile(r"(?:\b\d+(?:\.\d+)?%?|\$\s?\d|\b(?:percent|percentage|times|million|billion|倍)\b)", re.I)
CLIMAX = re.compile(r"\b(?:the point|the pattern|the lesson|the answer|the conclusion|this is why|what matters|the strongest|most important|the surprising part|in other words)\b", re.I)
EXAMPLE = re.compile(r"\b(?:for example|for instance|consider|take |in the case of|an example|anecdote|story of|case study|\b(?:Chegg|Allbirds|Ford)\b)\b", re.I)

def sentences(text):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", text.replace("\n", " ")) if x.strip()]

def thesis(text):
    lines=text.splitlines(); title=""; sub=""; quote=[]; first=""; h1=None
    for i,l in enumerate(lines):
        if not title and re.match(r"^\s*#\s+",l): title=re.sub(r"^\s*#\s+", "", l).strip(); h1=i
    if h1 is not None:
        for l in lines[h1+1:h1+5]:
            m=re.match(r"^\s*\*([^*\n]+)\*\s*$",l)
            if m: sub=m.group(1); break
    for l in lines:
        if re.match(r"^\s*>\s+",l): quote.append(re.sub(r"^\s*>\s+", "", l))
    start=(h1+1 if h1 is not None else 0)
    for i in range(start,len(lines)):
        l=lines[i].strip()
        if not l or l.startswith("#") or l.startswith(">") or l.startswith("!") or (l.startswith("*") and l.endswith("*")): continue
        first=l; break
    return "Title: %s\nSubtitle: %s\nTLDR: %s\nOpening: %s"%(title,sub," ".join(quote),first)

def deterministic(text):
    ss=sentences(text); findings=[]
    for i,s in enumerate(ss):
        if HEDGE.search(s):
            nearby=ss[max(0,i-2):min(len(ss),i+3)]
            if any(NUM.search(x) or CLIMAX.search(x) for x in nearby):
                findings.append("BAD_HEDGE: caveat/hedge sits within ~2 sentences of numeric or climactic evidence: %s"%s)
        if EXAMPLE.search(s) and NEG.search(s):
            if any(POS.search(x) for x in ss[max(0,i-2):min(len(ss),i+3)]):
                findings.append("UNDERCUT_EXAMPLE: negative example frame is juxtaposed with a positive thesis/mechanism claim: %s"%s)
    # Also catch explicit named examples even when the lead-in is in a preceding sentence.
    for i,s in enumerate(ss):
        if NEG.search(s) and any(EXAMPLE.search(x) for x in ss[max(0,i-1):i+1]):
            findings.append("UNDERCUT_EXAMPLE: example appears to fail/backfire against a nearby positive mechanism claim: %s"%s)
    return list(dict.fromkeys(findings))

def _doppler_secret(name, project="agent-stack", config="prd"):
    """Fetch a secret directly from doppler's persistent machine-level auth.
    Works whether or not the caller wrapped the process in `doppler run` --
    doppler CLI auth lives in its own config file, not in shell env vars."""
    try:
        import subprocess
        out = subprocess.run(["doppler", "secrets", "get", name, "-p", project, "-c", config, "--plain"],
                              capture_output=True, text=True, timeout=15)
        val = out.stdout.strip()
        return val if out.returncode == 0 and val else None
    except Exception:
        return None

def llm_judge(text):
    base = os.environ.get("MEDIUM_LLM_BASE_URL") or "https://api.openai.com/v1"
    model = os.environ.get("MEDIUM_LLM_MODEL") or "gpt-4o"
    key = os.environ.get("MEDIUM_LLM_KEY") or os.environ.get("OPENAI_API_KEY") or _doppler_secret("OPENAI_API_KEY")
    if not key: return None, "BLOCKED_LLM: no key in env and doppler fetch failed (need OPENAI_API_KEY in doppler project agent-stack/prd, or set MEDIUM_LLM_KEY)"
    url=base.rstrip("/")+"/chat/completions"
    prompt=("Extract every example/anecdote and judge it against the article thesis. Return JSON only: {\"examples\":[{\"example\":string,\"verdict\":\"support\"|\"neutral\"|\"undercut\",\"reason\":string}]} .\nTHESIS:\n"+thesis(text)+"\nARTICLE:\n"+text)
    req=urllib.request.Request(url,data=json.dumps({"model":model,"temperature":0,"messages":[{"role":"system","content":"You are a rigorous internal-consistency editor."},{"role":"user","content":prompt}]}).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=45) as r: obj=json.load(r)
        raw=obj["choices"][0]["message"]["content"]; raw=re.sub(r"^```json\s*|\s*```$","",raw.strip())
        return json.loads(raw), None
    except Exception as e: return None, "LLM_ERROR: %s"%e

def main(path):
    try: text=open(path,encoding="utf-8").read()
    except OSError as e: print("FAIL\n- cannot read article: %s"%e); return 1
    findings=deterministic(text); report, status=llm_judge(text)
    if report:
        for x in report.get("examples",[]):
            if str(x.get("verdict","")).lower()=="undercut": findings.append("UNDERCUT_EXAMPLE (LLM): %s — %s"%(x.get("example",""),x.get("reason","")))
    print("Internal consistency gate: %s"% ("FAIL" if findings else "PASS"))
    print("Thesis extracted: %s"%thesis(text).splitlines()[0])
    if status: print(status)
    if report: print("LLM example judgments: %d"%len(report.get("examples",[])))
    for f in findings: print("- "+f)
    return 1 if findings else 0

if __name__=="__main__":
    if len(sys.argv)!=2: print("Usage: python3 medium-consistency-gate.py <article.md>"); sys.exit(1)
    sys.exit(main(sys.argv[1]))
