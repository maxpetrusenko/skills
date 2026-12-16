#!/usr/bin/env python3
"""Regression suite for the hear daemon's text filters. No audio, no network.

Run: python3 ~/.hermes/scripts/test_hear_filters.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hd", os.path.join(HERE, "hear_daemon.py"))
hd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hd)

fails = []


def check(name, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  (got {got!r}, want {want!r})"))
    if not ok:
        fails.append(name)


# ---- is_junk: boilerplate, tags and fragments carry nothing
check("empty is junk", hd.is_junk(""), True)
check("bare pronoun is junk", hd.is_junk("you"), True)
check("thanks for watching is junk", hd.is_junk("Thanks for watching!"), True)
check("sign-off + subscribe is junk",
      hd.is_junk("Thank you for watching. Please subscribe and like."), True)
check("music tag is junk", hd.is_junk("(music)"), True)
check("pause tag is junk", hd.is_junk("[Pause]"), True)
check("subtitle credit is junk", hd.is_junk("Subtitles by Amara.org"), True)
check("ok is junk", hd.is_junk("Ok."), True)
check("real sentence is not junk",
      hd.is_junk("We need idempotency keys on the booking endpoint."), False)
check("short real reply is not junk", hd.is_junk("Yes, exactly, right?"), False)

# ---- sanitize: tags dropped, stock phrases dropped per sentence, loops collapsed
check("tag stripped", hd.sanitize("Hello [music] there"), "Hello there")
check("hallucination dropped, speech kept",
      hd.sanitize("Thanks for watching. We need idempotency keys."),
      "We need idempotency keys.")
check("decode loop collapsed",
      hd.sanitize("Backpressure sheds load. Backpressure sheds load."),
      "Backpressure sheds load.")
check("two different sentences both kept",
      hd.sanitize("Backpressure sheds load. Then the queue drains."),
      "Backpressure sheds load. Then the queue drains.")

# ---- strip_prefix_overlap: drop re-heard speech, never new speech
prev = "So the reconciler must never double book a parking spot."
check("repeated prefix stripped, new tail kept",
      hd.strip_prefix_overlap(prev, prev + " A unique constraint guards that."),
      "A unique constraint guards that.")
check("pure repeat returns the whole line",
      hd.strip_prefix_overlap(prev, prev), prev)
check("near-duplicate is not stripped",
      hd.strip_prefix_overlap("Checkpoint 1, the reconciler must never double book a parking spot.",
                              "Checkpoint 2. The reconciler must never double book a parking spot."),
      "Checkpoint 2. The reconciler must never double book a parking spot.")
check("empty previous line passes through", hd.strip_prefix_overlap("", prev), prev)
check("two-word previous line passes through",
      hd.strip_prefix_overlap("so the", "so the reconciler must never double book a spot."),
      "so the reconciler must never double book a spot.")

# the historical bug: ten near-identical soak lines were all deleted as junk
soak = "Soak line 1 the reconciler must never double book a parking spot."
survivors = []
for i in range(1, 11):
    line = f"Soak line {i} the reconciler must never double book a parking spot."
    survivors.append(hd.strip_prefix_overlap(soak, line))
check("ten near-duplicate soak lines all survive", all(s.strip() for s in survivors), True)

# ---- repeat_of_last: decode loops only, scoped to the same track
st = {"last_text": {"OTHER": "Backpressure means the queue sheds load."},
      "last_text_ts": {"OTHER": 1000.0}}
check("identical line within a minute repeats",
      hd.repeat_of_last(st, "OTHER", "Backpressure means the queue sheds load.", 1010.0), True)
check("other track is not suppressed",
      hd.repeat_of_last(st, "YOU", "Backpressure means the queue sheds load.", 1010.0), False)
check("different sentence is not a repeat",
      hd.repeat_of_last(st, "OTHER", "Vector index tuning trades recall for latency.", 1010.0), False)
check("repeat after the window is kept",
      hd.repeat_of_last(st, "OTHER", "Backpressure means the queue sheds load.", 1100.0), False)

# ---- already_said: catches the re-worded repeat a longer window produces
st2 = {"last_text": {"OTHER": "Idempotency keys on the booking endpoints stop a retry from "
                              "doubling a reservation. Backpressure means the queue sheds load "
                              "instead of growing without a bound."},
       "last_text_ts": {"OTHER": 1000.0}}
check("re-rendered suffix dropped",
      hd.already_said(st2, "OTHER", "Backpressure means the queue sheds load instead of growing "
                                   "without a bound.", 1010.0), True)
check("new sentence kept",
      hd.already_said(st2, "OTHER", "The cross encoder reranks the top twenty candidates before "
                                   "the model answers.", 1010.0), False)
check("short contained fragment not dropped",
      hd.already_said(st2, "OTHER", "the queue", 1010.0), False)
check("contained but stale kept",
      hd.already_said(st2, "OTHER", "Backpressure means the queue sheds load instead of growing "
                                   "without a bound.", 1200.0), False)

print()
if fails:
    print(f"{len(fails)} failed: {fails}")
    sys.exit(1)
print("all filter tests passed")
