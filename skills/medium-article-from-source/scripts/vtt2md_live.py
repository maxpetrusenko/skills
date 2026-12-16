#!/usr/bin/env python3
"""Convert a YouTube LIVE rolling-caption VTT into a clean [MM:SS] transcript.

WHY THIS EXISTS (2026-08-17, american-war-machine/T0oqR_IimvA, 3h13m):
YouTube live/auto captions for long videos emit alternating cues - a TAGGED
line holding the FULL sliding caption window (word-level <c> timestamps) and
a CLEAN mirror line holding only the FIRST display line of that window.
`vtt2md.py` "prefers the clean duplicate" and therefore concatenates
truncated windows -> 63K words / 4.2K one-line paragraphs of overlapping
fragments for a video whose real speech is ~35K words. This script uses the
TAGGED windows and overlap-strips consecutive ones (longest suffix of the
previous normalized window == prefix of the current), flushes sentences on
punctuation, and groups into ~45-word paragraphs with the earliest [MM:SS].

CHECK DURATION FIRST: `yt-dlp --skip-download --print "%(duration)s" <url>`.
Feature-length docs (3h+) are the likely trigger for this caption format.
Sanity: words ~= duration_sec * 3 (about 180 wpm). A 3h13m video ~ 35K words.
If you get ~2x that with one-line fragments, you hit rolling captions.

Usage:
    python3 vtt2md_live.py input.vtt transcript.md --title "T" --url "U" --id I
"""
import argparse
import html
import re

def norm(s):
    return re.sub(r'[^a-z0-9\s]', '', s.lower())

def parse_vtt(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    windows = []  # (start_sec, full_text)
    i, n = 0, len(lines)
    while i < n:
        m = re.match(r'^(\d{2}):(\d{2}):(\d{2})\.\d{3}\s+-->\s+(\d{2}):(\d{2}):(\d{2})', lines[i])
        if not m:
            i += 1
            continue
        start = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
        j = i + 1
        block = []
        while j < n and lines[j].strip():
            block.append(lines[j])
            j += 1
        i = j
        txt = re.sub(r'<[^>]+>', '', ' '.join(block)).strip()
        txt = html.unescape(txt)
        txt = re.sub(r'\s+', ' ', txt)
        if txt and txt != '[music]' and not re.match(r'^[\s.]+$', txt):
            windows.append((start, txt))
    return windows

def overlap_len(prev_norm, nt):
    maxlen = min(len(prev_norm), len(nt))
    for k in range(maxlen, 0, -1):
        if prev_norm.endswith(nt[:k]):
            return k
    return 0

def build(windows):
    paragraphs = []  # (start_sec, text)
    cur_text, cur_start, last_norm = '', None, ''
    for start, txt in windows:
        nt = norm(txt)
        ov = overlap_len(last_norm, nt)
        if ov >= 8:
            # drop the overlapping prefix from txt (map normalized chars back to words)
            k = 0
            r = ''
            for w in nt.split():
                r += w + ' '
                if len(r.strip()) >= ov:
                    k = len(r.strip().split())
                    break
            add = ' '.join(txt.split()[k:])
        else:
            add = txt
        if cur_text and len(cur_text.split()) + len(add.split()) > 45:
            paragraphs.append((cur_start, cur_text))
            cur_text, cur_start = add, start
        else:
            if not cur_text:
                cur_start = start
            cur_text = (cur_text + ' ' + add).strip() if cur_text else add
        last_norm = nt
    if cur_text:
        paragraphs.append((cur_start, cur_text))
    return paragraphs

def dedupe(p):
    # drop exact-duplicate adjacent sentences (rolling artifacts like "put in. put in.")
    sents = re.split(r'(?<=[.!?])\s+', p)
    out = []
    for s in sents:
        s = s.strip()
        if not s:
            continue
        if out and re.sub(r'\s+', ' ', s).lower() == re.sub(r'\s+', ' ', out[-1]).lower():
            continue
        out.append(s)
    return ' '.join(out)

def mmss(sec):
    return f'{int(sec // 60):02d}:{int(sec % 60):02d}'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('vtt')
    ap.add_argument('out')
    ap.add_argument('--title', default='')
    ap.add_argument('--url', default='')
    ap.add_argument('--id', default='')
    a = ap.parse_args()

    windows = parse_vtt(a.vtt)
    paras = build(windows)
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('# Transcript\n\n')
        if a.title:
            f.write(f'Source: {a.title}\n')
        if a.url:
            f.write(f'URL: {a.url}\n')
        if a.id:
            f.write(f'videoId: {a.id}\n')
        f.write('\n')
        for start, p in paras:
            f.write(f'[{mmss(start)}] {dedupe(p)}\n\n')
    words = sum(len(p.split()) for _, p in paras)
    print(f'windows={len(windows)} paragraphs={len(paras)} words={words}')
    print('SANITY: words ~= duration_sec * 3 (180 wpm). If words ~= 2x that with one-line fragments, you hit rolling captions and this script should have fixed it.')

if __name__ == '__main__':
    main()
