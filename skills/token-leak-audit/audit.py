#!/usr/bin/env python3
"""token-leak-audit: rank token leaks in agent traces. Stdlib only.

Usage: audit.py PATH [PATH ...] [--top N] [--json] [--break-tokens N] [--ctx-threshold N]
Formats auto-detected: Claude Code transcripts, Codex rollouts, generic JSONL.
Estimates are heuristics; see the "How numbers are computed" footer.
"""
import argparse, json, os, re, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trace_parsers import find_files, parse  # noqa: E402

LARGE = re.compile(r"opus|fable|gpt-5(?!.*(mini|nano|luna))|\bo[13]\b|-pro\b", re.I)
READ_TOOLS = {"read", "grep", "glob", "ls", "list", "view", "search"}
SHELL_TOOLS = {"bash", "exec_command", "shell", "local_shell_call", "run_command"}
READ_CMD = re.compile(r"^\s*(ls|cat|grep|rg|head|tail|sleep|pwd|wc|find|echo|stat|which|tree|git\s+(status|log|diff|show))\b")
SECRET = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|Bearer\s+\S+|Basic\s+[A-Za-z0-9+/=]{8,}|(?i:api[_-]?key|token|secret|password|passwd)\s*[=:]\s*\S+"
    r"|[A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|API_?KEY|ACCESS_?KEY)[A-Z0-9_]*=\S+"
    r"|\b(?:AKIA|ASIA)[A-Z0-9]{12,}|github_pat_\w+|\bgh[pousr]_\w+|xox[a-z]-\S+|AIza[\w-]{20,}"
    r"|eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]*|-----BEGIN[A-Z ]*PRIVATE KEY-----|[a-z][a-z0-9+.-]*://[^\s:/@]+:[^\s@]+@)")


def redact(s, n=80):
    s = SECRET.sub("[REDACTED]", " ".join(str(s).split()))
    return s if len(s) <= n else s[: n - 3] + "..."


def short_model(m):
    return re.sub(r"^claude-|-\d{8}$", "", m or "?")


def is_trivial(turn, thresh_out):
    if len(turn.calls) != 1 or turn.out > thresh_out or not LARGE.search(turn.model):
        return False
    _, name, inp = turn.calls[0]
    n = name.lower()
    if n in READ_TOOLS:
        return True
    if n in SHELL_TOOLS:
        m = re.search(r'"(?:command|cmd)"\s*:\s*"((?:[^"\\]|\\.)*)"', inp) or re.match(r"(.*)", inp)
        cmd = m.group(1)
        return len(cmd) <= 120 and bool(READ_CMD.match(cmd)) and not re.search(r";|&&|>\s*[^&]", cmd.replace("2>&1", ""))
    return False


def analyze(s, a):
    T = s.turns
    n = len(T)
    r = {"path": s.path, "format": s.fmt, "turns": n, "bad_lines": s.bad_lines}
    r["models"] = dict(Counter(short_model(t.model) for t in T).most_common())
    inp, cr, cw, out = (sum(getattr(t, k) for t in T) for k in ("inp", "cr", "cw", "out"))
    r.update(input=inp, cache_read=cr, cache_write=cw, output=out,
             cache_hit_pct=round(100 * cr / (inp + cr + cw), 1) if inp + cr + cw else 0.0,
             peak_context=max((t.ctx for t in T), default=0), first_turn_prefix=T[0].ctx if T else 0,
             estimated_usage=any(t.est for t in T))
    hit = r["cache_hit_pct"]
    # cache breaks: big cache write after the first turn
    r["cache_breaks"] = [{"turn": t.idx, "cache_write": t.cw, "prev_cache_read": T[t.idx - 1].cr}
                         for t in T[1:] if t.cw > a.break_tokens]
    # tool results: size and re-read estimate (size x turns remaining after the producing turn)
    price = 0.1 if hit >= 50 else 1.0
    res = []
    for x in s.results:
        remaining = max(n - 1 - x.turn, 0)
        res.append({"turn": x.turn, "tool": x.name, "tokens": x.tokens, "remaining_turns": remaining,
                    "reread_tokens": x.tokens * remaining, "cost_equiv_tokens": round(x.tokens * remaining * price)})
    r["top_tool_results"] = sorted(res, key=lambda z: -z["reread_tokens"])[: a.top]
    r["oversized_results"] = sum(1 for z in res if z["tokens"] >= a.big_result)
    # duplicate calls
    groups = defaultdict(list)
    for t in T:
        for _, name, inp_s in t.calls:
            groups[(name, re.sub(r"\d{10,}", "N", inp_s))].append(t.idx)
    r["duplicate_calls"] = sorted(
        ({"tool": k[0], "input": redact(k[1]), "count": len(v), "turns": v[:10]} for k, v in groups.items() if len(v) >= 3),
        key=lambda z: -z["count"])[: a.top]
    # consecutive error runs (results in call order)
    runs, cur = [], []
    for x in s.results:
        if x.is_error:
            cur.append(x)
        else:
            if len(cur) >= 3:
                runs.append(cur)
            cur = []
    if len(cur) >= 3:
        runs.append(cur)
    r["error_runs"] = [{"length": len(c), "tool": c[0].name, "first_turn": c[0].turn} for c in runs]
    # trivial expensive turns
    triv = [t for t in T if is_trivial(t, a.trivial_out)]
    r["trivial_expensive_turns"] = {"count": len(triv), "context_tokens": sum(t.ctx for t in triv),
                                    "examples": [{"turn": t.idx, "model": short_model(t.model), "call": redact(f"{t.calls[0][1]} {t.calls[0][2]}")} for t in triv[:a.top]]}
    r["over_context_threshold"] = r["peak_context"] > a.ctx_threshold
    # per-area exposure (heuristic tokens, not exact billing)
    dup_extra = sum(len(g["turns"]) - 1 for g in r["duplicate_calls"])
    avg_ctx = (sum(t.ctx for t in T) / n) if n else 0
    r["exposure"] = {
        "context_snowballing": sum(b["cache_write"] for b in r["cache_breaks"]) + sum(t.inp for t in T[1:]) + max(r["peak_context"] - a.ctx_threshold, 0),
        "tool_output_blossoming": sum(z["cost_equiv_tokens"] for z in res if z["tokens"] >= a.big_result),
        "reasoning_overkill": r["trivial_expensive_turns"]["context_tokens"],
        "loop_risk": int(dup_extra * avg_ctx) + int(sum(e["length"] for e in r["error_runs"]) * avg_ctx),
    }
    return r


def build(paths, a):
    sessions = []
    for f in find_files(paths):
        s = parse(f)
        if s.turns:
            sessions.append(analyze(s, a))
    agg = {"sessions": len(sessions), "turns": sum(x["turns"] for x in sessions)}
    for k in ("input", "cache_read", "cache_write", "output"):
        agg[k] = sum(x[k] for x in sessions)
    tot = agg["input"] + agg["cache_read"] + agg["cache_write"]
    agg["cache_hit_pct"] = round(100 * agg["cache_read"] / tot, 1) if tot else 0.0
    agg["exposure"] = {k: sum(x["exposure"][k] for x in sessions) for k in
                       ("context_snowballing", "tool_output_blossoming", "reasoning_overkill", "loop_risk")}
    agg["ranked_areas"] = sorted(agg["exposure"].items(), key=lambda kv: -kv[1])
    agg["cache_breaks"] = sum(len(x["cache_breaks"]) for x in sessions)
    agg["over_threshold"] = sum(x["over_context_threshold"] for x in sessions)
    return {"summary": agg, "sessions": sorted(sessions, key=lambda x: -x["exposure"]["context_snowballing"])}


def k(n):
    return f"{n/1e6:.2f}M" if n >= 1e6 else f"{n/1e3:.1f}k" if n >= 1e4 else str(int(n))


def render(rep, a):
    S = rep["summary"]
    L = ["# Token Leak Audit", ""]
    L.append(f"**{S['sessions']} sessions, {S['turns']} turns** | input {k(S['input'])} fresh, {k(S['cache_read'])} cache-read, "
             f"{k(S['cache_write'])} cache-write, {k(S['output'])} output | cache hit {S['cache_hit_pct']}% | "
             f"{S['cache_breaks']} cache breaks | {S['over_threshold']} sessions over {k(a.ctx_threshold)} context")
    L += ["", "## Ranked leak areas (exposure, heuristic tokens)", "", "| # | Area | Exposure |", "|---|---|---|"]
    for i, (name, v) in enumerate(S["ranked_areas"], 1):
        L.append(f"| {i} | {name.replace('_', ' ')} | {k(v)} |")
    L += ["", "## Sessions", "", "| Session | Fmt | Turns | Models | Input | Cached | Cache-write | Output | Hit % | Peak ctx | Prefix |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in rep["sessions"]:
        models = ", ".join(f"{m}x{c}" for m, c in x["models"].items())
        L.append(f"| {os.path.basename(x['path'])[:22]} | {x['format']}{'*' if x['estimated_usage'] else ''} | {x['turns']} | {models[:40]} | "
                 f"{k(x['input'])} | {k(x['cache_read'])} | {k(x['cache_write'])} | {k(x['output'])} | {x['cache_hit_pct']} | "
                 f"{k(x['peak_context'])}{' !' if x['over_context_threshold'] else ''} | {k(x['first_turn_prefix'])} |")
    L.append("\n`*` = usage estimated from chars/4. `!` = peak context over threshold.")
    for x in rep["sessions"][: a.top]:
        L += ["", f"## {os.path.basename(x['path'])}"]
        if x["cache_breaks"]:
            L.append("- Cache breaks: " + "; ".join(f"turn {b['turn']} wrote {k(b['cache_write'])} (prev read {k(b['prev_cache_read'])})" for b in x["cache_breaks"][: a.top]))
        for z in x["top_tool_results"][:a.top]:
            L.append(f"- Tool result turn {z['turn']} {z['tool']}: {k(z['tokens'])} tok x {z['remaining_turns']} turns = {k(z['reread_tokens'])} re-read ({k(z['cost_equiv_tokens'])} cost-equiv)")
        for d in x["duplicate_calls"]:
            L.append(f"- Duplicate x{d['count']}: {d['tool']} `{d['input']}` (turns {d['turns'][:6]})")
        for e in x["error_runs"]:
            L.append(f"- Error run: {e['length']} consecutive failures starting turn {e['first_turn']} ({e['tool']})")
        t = x["trivial_expensive_turns"]
        if t["count"]:
            L.append(f"- Trivial expensive turns: {t['count']} (context {k(t['context_tokens'])}); e.g. " + "; ".join(f"t{e['turn']} {e['model']} `{e['call']}`" for e in t["examples"][:3]))
    L += ["", "## How numbers are computed",
          "- Context per turn = fresh input + cache read + cache write. Cache hit % = cache read / that sum.",
          f"- Cache break: cache_write > {a.break_tokens} tokens on a turn after the first.",
          "- Re-read = result tokens (chars/4) x turns remaining after it. Cost-equiv = re-read x 0.1 when session hit >= 50%, else x1.",
          "- Exposure: snowballing = break writes + fresh input after turn 1 + peak over threshold; blossoming = cost-equiv of results over "
          f"{a.big_result} tok; overkill = full context of trivial large-model turns; loop = extra duplicate calls and error-run length x avg context.",
          "- Claude Code splits one response over several lines; usage is deduped per message id (max)."]
    return "\n".join(L)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+")
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--json", action="store_true")
    p.add_argument("--break-tokens", type=int, default=10000)
    p.add_argument("--ctx-threshold", type=int, default=150000)
    p.add_argument("--big-result", type=int, default=2000, help="tool result tokens counted as oversized")
    p.add_argument("--trivial-out", type=int, default=300, help="max output tokens for a trivial turn")
    a = p.parse_args(argv)
    rep = build(a.paths, a)
    print(json.dumps(rep, indent=1) if a.json else render(rep, a))


if __name__ == "__main__":
    main()
