import re, sys, json, colorsys
from html.parser import HTMLParser
class V(HTMLParser):
    def __init__(s):
        super().__init__(); s.text=[]; s.skip=0; s.tags=[]; s.attrs=[]
    def handle_starttag(s,t,a):
        s.tags.append(t); s.attrs.append((t,dict(a)))
        if t in('style','script'): s.skip+=1
    def handle_endtag(s,t):
        if t in('style','script') and s.skip: s.skip-=1
    def handle_data(s,d):
        if not s.skip and d.strip(): s.text.append(d.strip())
def parse(path):
    raw=open(path,errors='replace').read(); v=V(); v.feed(raw); return raw,v
EMOJI=re.compile('[\U0001F300-\U0001FAFF☀-➿]')
def hexes(raw):
    out=[]
    for h in re.findall(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b',raw):
        if len(h)==3: h=''.join(c*2 for c in h)
        out.append(tuple(int(h[i:i+2],16)/255 for i in(0,2,4)))
    return out
def purple(raw):
    for r,g,b in hexes(raw):
        h,l,s=colorsys.rgb_to_hls(r,g,b)
        if 0.70<=h<=0.83 and s>0.25 and 0.15<l<0.9: return True
    return False
def report(checks):
    print(json.dumps({'passed':sum(1 for _,v in checks if v),'total':len(checks),'detail':{k:bool(v) for k,v in checks}}))
