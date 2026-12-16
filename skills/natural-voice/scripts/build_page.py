#!/usr/bin/env python3
"""build_page.py OUT.html CONFIG.json -> light comparison page: one player, script and small numbers table per track, in config order.
CONFIG: {"title": str, "note": str, "tracks": [{"title": str, "mp3": "file.mp3 (same folder as OUT.html)", "script": [lines],
         "metrics": {"Duration": "3:56", ...}}]}"""
import html, json, sys
out, cfg = sys.argv[1], json.load(open(sys.argv[2]))
e = html.escape
h = ['<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>%s</title>' % e(cfg["title"]),
     '<style>body{font:16px/1.5 system-ui;max-width:860px;margin:2em auto;padding:0 1em;color:#1a1a1a;background:#fff}h1{font-size:22px}h2{font-size:17px;margin:2em 0 .4em}audio{width:100%}'
     'table{border-collapse:collapse;width:100%}td,th{padding:5px 8px;vertical-align:top;border-top:1px solid #e5e5e5;text-align:left;font-weight:400}'
     '.m th{color:#666;font-size:13px}.m td{font-variant-numeric:tabular-nums}.s td:first-child{color:#666;width:2em}details{margin:.6em 0}summary{cursor:pointer;color:#444}</style>',
     '<h1>%s</h1><p>%s</p>' % (e(cfg["title"]), e(cfg["note"]))]
for t in cfg["tracks"]:
    h.append('<h2>%s</h2><audio controls preload=none src="%s"></audio>' % (e(t["title"]), e(t["mp3"])))
    m = t["metrics"]
    h.append('<table class=m><tr>%s</tr><tr>%s</tr></table>' % ("".join("<th>%s</th>" % e(k) for k in m), "".join("<td>%s</td>" % e(str(v)) for v in m.values())))
    h.append('<details><summary>Script</summary><table class=s>%s</table></details>' % "".join("<tr><td>%d</td><td>%s</td></tr>" % (i + 1, e(s)) for i, s in enumerate(t["script"])))
open(out, "w").write("\n".join(h))
