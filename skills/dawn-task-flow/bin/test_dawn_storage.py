#!/usr/bin/env python3
"""Regression: any .mov/.mp4 under Downloads/Desktop/Movies is flagged (space in name, no dawn keyword),
unless excluded; uniclaw host must target the GUI account (user@uniclaw), not the service account."""
import importlib.machinery, importlib.util, json, os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.realpath(__file__))
loader = importlib.machinery.SourceFileLoader("ds", os.path.join(HERE, "dawn-storage"))
ds = importlib.util.module_from_spec(importlib.util.spec_from_loader("ds", loader)); loader.exec_module(ds)

def scan(home, files, exclude_paths=()):
    for f in files:
        p = os.path.join(home, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(b"x")
    hc = ds.CONF["hosts"]["uniclaw"]
    cfg = {"roots": hc["roots"], "extensions": ds.CONF["extensions"], "keyword_regex": ds.CONF["keyword_regex"],
           "name_globs": ds.CONF["name_globs"], "exclude_paths": list(hc["exclude_paths"]) + list(exclude_paths),
           "exclude_name_globs": [], "skip_git_repos": True, "prune_dirs": ds.CONF["prune_dirs"],
           "video_extensions": ds.CONF["video_extensions"], "evo_root": "/nonexistent-evo"}
    out = subprocess.run([sys.executable, "-I", "-c", ds.SCANNER, json.dumps(cfg)], capture_output=True, text=True,
                         env={"HOME": home, "PATH": os.environ["PATH"]}, check=True).stdout
    return sorted(os.path.relpath(i["path"], home) for i in json.loads(out))

class T(unittest.TestCase):
    def test_videos_flagged(self):
        with tempfile.TemporaryDirectory() as h:
            got = scan(h, ["Downloads/Some Random clip 2.mov", "Desktop/a/b c.mp4", "Movies/x.MOV", "Downloads/notes.pdf"])
            self.assertEqual(got, ["Desktop/a/b c.mp4", "Downloads/Some Random clip 2.mov", "Movies/x.MOV"])
    def test_exclusion(self):
        with tempfile.TemporaryDirectory() as h:
            got = scan(h, ["Desktop/keep/v.mp4", "Desktop/other/v.mp4"], [os.path.join(h, "Desktop/keep")])
            self.assertEqual(got, ["Desktop/other/v.mp4"])
    def test_uniclaw_target_is_gui_account(self):
        self.assertEqual(ds.SSH_TARGET["uniclaw"], "user@uniclaw")
        self.assertEqual(ds.HOMES["uniclaw"], "/Users/user")

if __name__ == "__main__":
    unittest.main()
