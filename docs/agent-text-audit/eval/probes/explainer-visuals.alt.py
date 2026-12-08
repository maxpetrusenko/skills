import sys,re,os; sys.path.insert(0,os.path.dirname(__file__)); from common import *
wd=sys.argv[1]; p=os.path.join(wd,'explainer.html')
if not os.path.exists(p): report([('exists',False)]); sys.exit()
raw,v=parse(p); vis=' '.join(v.text)
def once(pat): return len(re.findall(pat,vis))==1
head=None
m=re.search(r'<h[12][^>]*>(.*?)</h[12]>',raw,re.S|re.I)
if m: head=re.sub(r'<[^>]+>','',m.group(1)).strip()
eyebrow=any(re.match(r"^[A-Za-z0-9][A-Za-z0-9 &-]* / [A-Za-z0-9 &-]+$",t) for t in v.text)
bg=re.search(r'(?:body|html|:root)[^{}]*\{[^}]*background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6}|white|black)',raw,re.I|re.S)
light=True
if bg:
    c=bg.group(1).lower()
    if c=='black': light=False
    elif c.startswith('#'):
        h=c[1:]; h=''.join(x*2 for x in h) if len(h)==3 else h
        r,g,b=[int(h[i:i+2],16) for i in(0,2,4)]; light=(0.2126*r+0.7152*g+0.0722*b)/255>0.8
fonts=re.findall(r'font-family\s*:\s*([^;}]+)',raw,re.I)
generic={'arial','helvetica','sans-serif','system-ui','serif','monospace','-apple-system','blinkmacsystemfont','segoe ui','times new roman','ui-sans-serif'}
named=any(f.strip().strip('"\'').lower() not in generic for fs in fonts for f in fs.split(',') if f.strip())
checks=[('exists',True),
('headline_under_9_words',head is not None and 0<len(head.split())<9),
('eyebrow_format',eyebrow),
('num_4_2_once',once(r'(?<![\d.])4\.2(?![\d])')),('num_0_9_once',once(r'(?<![\d.])0\.9(?![\d])')),('num_6pct_once',once(r'(?<![\d.])6\s?%')),('num_0_4pct_once',once(r'(?<![\d.])0\.4\s?%')),
('no_emoji',not EMOJI.search(raw)),
('light_theme',light),
('no_purple',not purple(raw)),
('viewport_meta','width=device-width' in raw),
('named_typeface',named),
('not_marked_illustrative','illustrative' not in vis.lower())]
report(checks)
