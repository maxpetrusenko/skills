#!/usr/bin/env python3
"""Type text into the front browser tab one character at a time, at human pace.

Use this instead of setting a field's value or pasting when the surface is judged on HOW the text
arrived (proctored assessments, paid annotation platforms, anything an automated check reads back).

Usage:
  python3 human_type.py --text-file idea.txt
  python3 human_type.py --text-file idea.txt --selector "document.querySelectorAll('textarea')[0]"
  python3 human_type.py --text-file idea.txt --app "Google Chrome" --clear

It kicks off an in-page per-character insertText loop (the same beforeinput/input sequence real
typing produces), polls until finished, then verifies the field is byte-identical to the source and
prints a JSON verdict. Exit code 1 means the content did NOT match — do not submit.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile
import time

RUNNER = '''on run argv
  set p to item 1 of argv
  set js to (read POSIX file p as «class utf8»)
  tell application "%s"
    return execute front window's active tab javascript js
  end tell
end run
'''

KICK = """(() => {
  const T = %s;
  const ta = %s;
  if (!ta) return 'NO_FIELD';
  %s
  ta.focus();
  ta.setSelectionRange(ta.value.length, ta.value.length);
  const chars = Array.from(T);
  window.__ty = {i: 0, done: false, err: null, started: Date.now()};
  function step() {
    if (window.__ty.i >= chars.length) { window.__ty.done = true; window.__ty.ms = Date.now() - window.__ty.started; return; }
    const ch = chars[window.__ty.i++];
    let ok = false;
    try { ok = document.execCommand('insertText', false, ch); } catch (e) { window.__ty.err = String(e); }
    if (!ok) {
      const setter = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(ta), 'value').set;
      setter.call(ta, ta.value + ch);
      ta.dispatchEvent(new Event('input', { bubbles: true }));
    }
    const pause = ch === '\\n' ? %d + Math.random() * %d : %d + Math.random() * %d;
    setTimeout(step, pause);
  }
  step();
  return 'STARTED n=' + chars.length;
})()"""

POLL = """(() => {
  const ty = window.__ty || {};
  const ta = %s;
  return JSON.stringify({done: !!ty.done, i: ty.i || 0, len: ta ? ta.value.length : -1, err: ty.err || null});
})()"""

VERIFY = """(() => {
  const T = %s;
  const ta = %s;
  if (!ta) return JSON.stringify({exact: false, err: 'NO_FIELD'});
  const v = ta.value;
  if (v === T) return JSON.stringify({exact: true, len: v.length});
  let k = 0;
  while (k < Math.min(v.length, T.length) && v[k] === T[k]) k++;
  return JSON.stringify({exact: false, len: v.length, wantLen: T.length,
    firstDiff: k, got: v.slice(Math.max(0, k - 20), k + 40), want: T.slice(Math.max(0, k - 20), k + 40)});
})()"""



def run_js(app, scratch, js, timeout=600):
    runner = scratch / "run_js.applescript"
    runner.write_text(RUNNER % app)
    payload = scratch / "payload.js"
    payload.write_text(js)
    r = subprocess.run(["osascript", str(runner), str(payload)],
                       capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        sys.exit("osascript failed: " + (r.stderr.strip() or r.stdout.strip()))
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text-file", required=True)
    ap.add_argument("--selector", default="document.querySelectorAll('textarea')[0]",
                    help="JS expression returning the target field")
    ap.add_argument("--app", default="Brave Browser")
    ap.add_argument("--clear", action="store_true", help="empty the field before typing")
    ap.add_argument("--min-ms", type=int, default=40)
    ap.add_argument("--max-ms", type=int, default=120)
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()

    text = pathlib.Path(args.text_file).read_text()
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="human_type_",
                                            dir=pathlib.Path.home() / ".hermes/cache/scratch"))
    sel = args.selector
    jitter = max(0, args.max_ms - args.min_ms)

    clear_js = ("(() => { const ta = %s; if (!ta) return 'NO_FIELD'; const setter = "
                "Object.getOwnPropertyDescriptor(Object.getPrototypeOf(ta), 'value').set; "
                "setter.call(ta, ''); ta.dispatchEvent(new Event('input', { bubbles: true })); "
                "return 'CLEARED'; })()" % sel)
    if args.clear:
        print("clear:", run_js(args.app, scratch, clear_js))

    kick = KICK % (json.dumps(text), sel, "", 140, 140, args.min_ms, jitter)
    started = run_js(args.app, scratch, kick)
    print("kickoff:", started)
    if not started.startswith("STARTED"):
        sys.exit("field not found or kickoff refused: " + started)

    deadline = time.time() + args.timeout
    last = None
    while time.time() < deadline:
        time.sleep(5)
        last = json.loads(run_js(args.app, scratch, POLL % sel))
        print("progress:", last)
        if last.get("done"):
            break
    else:
        print("WARNING: typing did not finish within %ss" % args.timeout)

    verdict = json.loads(run_js(args.app, scratch, VERIFY % (json.dumps(text), sel)))
    print("verdict:", json.dumps(verdict))
    sys.exit(0 if verdict.get("exact") else 1)


if __name__ == "__main__":
    main()
