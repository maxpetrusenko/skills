#!/usr/bin/env python3
"""Filter agent-browser scan output for the LinkedIn likes lane (stdin -> stdout).
Run with LIKE_SCAN_DIR=<scratch dir> so seen/candidates/audit files land there."""
import json, re, sys, os

SCRATCH = os.environ.get("LIKE_SCAN_DIR") or os.path.dirname(os.path.abspath(__file__))
LIKES = "/Users/maxsmacmini/.hermes/scripts/state/linkedin-engage/likes.jsonl"

def sanitize(s):
    s = re.sub(r"[^\x20-\x7E]", " ", s or "")
    return re.sub(r"\s+", " ", s).strip()

def parse_raw(raw):
    raw = raw.strip()
    try:
        inner = json.loads(raw)
        if isinstance(inner, str):
            return json.loads(inner)
        return inner
    except Exception:
        pass
    for i, ch in enumerate(raw):
        if ch in "[{":
            try:
                inner = json.loads(raw[i:])
                if isinstance(inner, str):
                    return json.loads(inner)
                return inner
            except Exception:
                continue
    raise ValueError("unparseable output")

def load_liked_keys():
    keys = set()
    if os.path.exists(LIKES):
        for line in open(LIKES, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except Exception:
                continue
            k = row.get("key")
            if k:
                keys.add(sanitize(k).lower())
    return keys

TOPIC = re.compile(r"(\bAI\b|agent|LLM|GPT|model|engineer|hiring|hire|job|startup|founder|developer|software|data|cloud|python|typescript|react\b|next\.js|\bAPI\b|machine learning|\bML\b|robot|RAG|code|coding|tech\b|SaaS|devops|platform|recruit)", re.I)

def main():
    raw = sys.stdin.read()
    cards = parse_raw(raw)
    seen_f = os.path.join(SCRATCH, "seen_tokens.json")
    seen = set(json.load(open(seen_f))) if os.path.exists(seen_f) else set()
    liked = load_liked_keys()
    with open(os.path.join(SCRATCH, "cards_audit.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(cards, ensure_ascii=False) + "\n")
    cands_f = os.path.join(SCRATCH, "candidates.jsonl")
    n_new = 0
    out = []
    for c in cards:
        tok = sanitize(c.get("token") or "")
        if not tok or tok in seen:
            continue
        seen.add(tok)
        n_new += 1
        state = c.get("state") or ""
        text = sanitize(c.get("text") or "")
        actor = sanitize(c.get("actor") or "")
        unliked = "no reaction" in state.lower()
        key = ((actor + ": ") if actor else "") + text[:60]
        kl = key.lower()
        skip = any(len(kl) > 8 and len(k) > 8 and kl[:40] == k[:40] for k in liked)
        topical = bool(TOPIC.search(text))
        rec = {"token": tok, "state": state, "text": text, "actor": actor, "actorUrl": c.get("actorUrl") or "", "unliked": unliked, "topical": topical, "skip": skip}
        out.append(rec)
        if unliked and topical and not skip:
            with open(cands_f, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    json.dump(sorted(seen), open(seen_f, "w"))
    for c in out:
        flag = "CAND" if (c["unliked"] and c["topical"] and not c["skip"]) else "----"
        print(f"{flag} {c['token'][:26]} | {c['actor'][:30]} | {(c.get('actorUrl') or '')[:55]} | {c['text'][:90]}")
    print(f"SUMMARY new={n_new} unliked={sum(1 for c in out if c['unliked'])} topical={sum(1 for c in out if c['topical'])}")

if __name__ == "__main__":
    main()
