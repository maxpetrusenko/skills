"""Trace parsers for token-leak-audit. Stdlib only. Never raise on unknown shapes.

Normalized model:
  Session: path, fmt, turns[Turn], results[Result]
  Turn:    idx, model, inp (uncached input), cr (cache read), cw (cache write), out,
           calls[(call_id, name, input_str)]
  Result:  turn (idx of calling turn), call_id, name, tokens (chars/4), is_error
Context of a turn = inp + cr + cw.
"""
import json
import os

CLAUDE_TYPES = {"assistant", "user", "system", "attachment", "summary", "queue-operation"}
CODEX_TYPES = {"session_meta", "response_item", "event_msg", "turn_context", "world_state", "compacted"}


class Turn:
    def __init__(self, idx, model="?", inp=0, cr=0, cw=0, out=0, est=False):
        self.idx, self.model, self.inp, self.cr, self.cw, self.out = idx, model or "?", inp, cr, cw, out
        self.calls = []  # (call_id, name, input_str)
        self.est = est   # tokens estimated from chars/4 (no usage)

    @property
    def ctx(self):
        return self.inp + self.cr + self.cw


class Result:
    def __init__(self, turn, call_id, name, tokens, is_error):
        self.turn, self.call_id, self.name, self.tokens, self.is_error = turn, call_id, name, tokens, is_error


class Session:
    def __init__(self, path, fmt):
        self.path, self.fmt = path, fmt
        self.turns, self.results, self.bad_lines = [], [], 0


def est_tokens(x):
    if x is None:
        return 0
    if not isinstance(x, str):
        try:
            x = json.dumps(x, ensure_ascii=False)
        except Exception:
            x = str(x)
    return (len(x) + 3) // 4


def text_of(c):
    """Flatten str / list-of-blocks content to text."""
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "".join(text_of(b.get("text", b.get("content", "")) if isinstance(b, dict) else b) for b in c)
    if isinstance(c, dict):
        return text_of(c.get("text", c.get("content", "")))
    return "" if c is None else str(c)


def _int(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else 0


def iter_json(path, sess):
    try:
        f = open(path, "r", encoding="utf-8", errors="replace")
    except OSError:
        return
    with f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                sess.bad_lines += 1
                continue
            if isinstance(d, dict):
                yield d
            else:
                sess.bad_lines += 1


def detect(path):
    """Vote on first ~50 parsable dicts."""
    votes = {"claude": 0, "codex": 0, "generic": 0}
    s = Session(path, "?")
    for i, d in enumerate(iter_json(path, s)):
        if i > 50:
            break
        t = d.get("type")
        if t in CODEX_TYPES and isinstance(d.get("payload"), dict):
            votes["codex"] += 1
        elif isinstance(d.get("message"), dict) or t in CLAUDE_TYPES:
            votes["claude"] += 1
        elif "role" in d or "tool_name" in d:
            votes["generic"] += 1
    best = max(votes, key=votes.get)
    return best if votes[best] else "generic"


# ---------------- Claude Code ----------------
def parse_claude(path):
    s = Session(path, "claude")
    by_id, order = {}, []
    pending = {}  # tool_use_id -> (turn_idx_key, name)
    raw_results = []
    for d in iter_json(path, s):
        m = d.get("message")
        if not isinstance(m, dict):
            continue
        if d.get("type") == "assistant" and m.get("role", "assistant") == "assistant":
            if m.get("model") == "<synthetic>":
                continue
            key = m.get("id") or d.get("requestId") or d.get("uuid") or str(len(order))
            u = m.get("usage") if isinstance(m.get("usage"), dict) else {}
            if key not in by_id:
                by_id[key] = Turn(len(order), m.get("model"))
                order.append(key)
            t = by_id[key]
            # one API response is split over several lines, each repeating usage: take max
            t.inp = max(t.inp, _int(u.get("input_tokens")))
            t.cr = max(t.cr, _int(u.get("cache_read_input_tokens")))
            t.cw = max(t.cw, _int(u.get("cache_creation_input_tokens")))
            t.out = max(t.out, _int(u.get("output_tokens")))
            if not u:
                t.est = True
            c = m.get("content")
            if isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        t.calls.append((b.get("id"), b.get("name") or "?", _norm_input(b.get("input"))))
                        pending[b.get("id")] = (key, b.get("name") or "?")
        elif d.get("type") == "user" and isinstance(m.get("content"), list):
            for b in m["content"]:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    raw_results.append((b.get("tool_use_id"), est_tokens(text_of(b.get("content"))), bool(b.get("is_error"))))
    s.turns = [by_id[k] for k in order]
    for cid, tok, err in raw_results:
        key, name = pending.get(cid, (None, "?"))
        if key is not None:
            s.results.append(Result(by_id[key].idx, cid, name, tok, err))
    return s


def _norm_input(inp):
    if isinstance(inp, str):
        return " ".join(inp.split())
    try:
        return json.dumps(inp, sort_keys=True, ensure_ascii=False)
    except Exception:
        return str(inp)


# ---------------- Codex rollouts ----------------
def _codex_error(out_text):
    import re
    m = re.search(r'"exit_code"\s*:\s*(-?\d+)', out_text) or re.search(r"exited with code (-?\d+)", out_text) \
        or re.search(r"Process exited with code (-?\d+)", out_text)
    return bool(m and int(m.group(1)) != 0)


def parse_codex(path):
    s = Session(path, "codex")
    model, pending, last_total = "?", [], None
    calls = {}  # call_id -> (turn_idx or None, name)
    unattached = []  # results whose call hasn't been flushed to a turn yet
    for d in iter_json(path, s):
        p = d.get("payload")
        if not isinstance(p, dict):
            continue
        t, pt = d.get("type"), p.get("type")
        if t == "turn_context" and p.get("model"):
            model = p["model"]
        elif t == "response_item" and pt in ("function_call", "custom_tool_call", "local_shell_call"):
            inp = p.get("arguments", p.get("input", p.get("action")))
            if isinstance(inp, str):
                try:
                    j = json.loads(inp)
                    inp = j
                except ValueError:
                    pass
            cid = p.get("call_id") or p.get("id")
            pending.append((cid, p.get("name") or pt, _norm_input(inp)))
            calls[cid] = [None, p.get("name") or pt]
        elif t == "response_item" and pt in ("function_call_output", "custom_tool_call_output"):
            txt = text_of(p.get("output"))
            unattached.append((p.get("call_id"), est_tokens(txt), _codex_error(txt)))
        elif t == "event_msg" and pt == "token_count":
            info = p.get("info")
            if not isinstance(info, dict):
                continue
            tot = info.get("total_token_usage") or {}
            tt = _int(tot.get("total_tokens"))
            if last_total is not None and tt == last_total:
                continue  # duplicate emission
            last_total = tt
            u = info.get("last_token_usage") or {}
            cached = _int(u.get("cached_input_tokens"))
            turn = Turn(len(s.turns), model, max(_int(u.get("input_tokens")) - cached, 0), cached,
                        _int(u.get("cache_write_input_tokens")), _int(u.get("output_tokens")))
            turn.calls = pending
            for cid, _, _ in pending:
                if cid in calls:
                    calls[cid][0] = turn.idx
            pending = []
            s.turns.append(turn)
    for cid, tok, err in unattached:
        ti, name = calls.get(cid, [None, "?"])
        if ti is None:  # calls after the last token_count: attribute to last turn
            ti = len(s.turns) - 1
        if ti >= 0:
            s.results.append(Result(ti, cid, name, tok, err))
    if pending and s.turns:
        s.turns[-1].calls.extend(pending)
    return s


# ---------------- Generic JSONL ----------------
def parse_generic(path):
    s = Session(path, "generic")
    last_call, ctx = None, 0
    for d in iter_json(path, s):
        role, content = d.get("role"), d.get("content")
        if role is None and "tool_name" not in d:
            continue
        txt = text_of(content)
        if role == "assistant" or (role is None and d.get("tool_name")):
            u = d.get("usage") if isinstance(d.get("usage"), dict) else None
            if u:
                t = Turn(len(s.turns), d.get("model"), _int(u.get("input_tokens")),
                         _int(u.get("cache_read_input_tokens")), _int(u.get("cache_creation_input_tokens")),
                         _int(u.get("output_tokens")))
            else:  # estimate: chars/4 of this message as output; input = running context
                t = Turn(len(s.turns), d.get("model"), ctx, 0, 0, est_tokens(txt), est=True)
            if d.get("tool_name"):
                cid = d.get("tool_call_id") or "g%d" % len(s.turns)
                t.calls.append((cid, d["tool_name"], _norm_input(d.get("tool_input"))))
                last_call = (cid, d["tool_name"], t.idx)
            s.turns.append(t)
        elif role in ("tool", "tool_result", "function"):
            if last_call:
                err = bool(d.get("is_error") or d.get("error"))
                s.results.append(Result(last_call[2], last_call[0], last_call[1], est_tokens(txt), err))
        ctx += est_tokens(txt)
    return s


PARSERS = {"claude": parse_claude, "codex": parse_codex, "generic": parse_generic}


def parse(path):
    try:
        return PARSERS[detect(path)](path)
    except Exception as e:  # never crash on odd shapes
        s = Session(path, "error")
        s.bad_lines = -1
        return s


def find_files(paths):
    out = []
    for p in paths:
        p = os.path.expanduser(p)
        if os.path.isdir(p):
            for r, _, fs in os.walk(p):
                out += [os.path.join(r, f) for f in fs if f.endswith(".jsonl")]
        elif os.path.isfile(p):
            out.append(p)
    return sorted(set(out))
