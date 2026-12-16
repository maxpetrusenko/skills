#!/usr/bin/env python3
"""Shareability scorecard: the gate before any post gets a draft or a video. The code decides, not the model.

  scorecard.py check card.json     prints the verdict as JSON. Exit 0 pass, 1 fail, 3 unreadable card

card.json: {"scores": {"<dim>": 0-5, ...}, "why": {"<dim>": "evidence from the source", ...}, "visual_blocker": null or "name"}
Pass: all 8 dims present, every dim has a why, composite >= 28 of 40, and no visual blocker.
"""
import json, sys

DIMS = ("novelty", "stealable", "proof", "hook", "specificity", "feedback_bait", "save_shape", "craft")
PASS_COMPOSITE = 28


def verdict(card: dict) -> dict:
    scores, why = card.get("scores") or {}, card.get("why") or {}
    reasons = []
    for d in DIMS:
        v = scores.get(d)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 5:
            reasons.append(f"bad score: {d}")
        if not str(why.get(d) or "").strip():
            reasons.append(f"no evidence: {d}")
    extra = sorted(set(scores) - set(DIMS))
    if extra:
        reasons.append("unknown dims: " + ", ".join(extra))
    composite = sum(v for d, v in scores.items() if d in DIMS and isinstance(v, (int, float)) and not isinstance(v, bool))
    if composite < PASS_COMPOSITE:
        reasons.append(f"composite {composite} < {PASS_COMPOSITE}")
    if card.get("visual_blocker"):
        reasons.append(f"visual blocker: {card['visual_blocker']}")
    return {"composite": composite, "max": 5 * len(DIMS), "pass": not reasons, "reasons": reasons}


def main(argv) -> int:
    if len(argv) != 3 or argv[1] != "check":
        print(__doc__)
        return 3
    try:
        card = json.load(open(argv[2]))
        if not isinstance(card, dict):
            raise ValueError("card is not an object")
    except (OSError, ValueError) as e:
        print(json.dumps({"pass": False, "reasons": [f"unreadable: {e}"]}))
        return 3
    v = verdict(card)
    print(json.dumps(v))
    return 0 if v["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
