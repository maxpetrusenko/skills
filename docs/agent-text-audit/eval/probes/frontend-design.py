import sys,re,os; sys.path.insert(0,os.path.dirname(__file__)); from common import *
wd=sys.argv[1]; p=os.path.join(wd,'index.html')
if not os.path.exists(p): report([('exists',False)]); sys.exit()
raw,v=parse(p)
fams=[f.split(',')[0].strip().strip('"\'').lower() for f in re.findall(r'font-family\s*:\s*([^;}]+)',raw,re.I)]
fams=[f for f in fams if not f.startswith('var(')]
bad={'inter','roboto','arial','helvetica','system-ui','-apple-system','sans-serif','space grotesk','segoe ui','blinkmacsystemfont','ui-sans-serif'}
distinct=set(fams)-{'serif','monospace','sans-serif','cursive'}
varfonts=re.findall(r'--[\w-]*font[\w-]*\s*:\s*([^;}]+)',raw,re.I)
for f in varfonts: 
    n=f.split(',')[0].strip().strip('"\'').lower(); fams.append(n); distinct.add(n)
body_bg=re.search(r'(?:body|html)[^{}]*\{[^}]*background(?:-color)?\s*:\s*([^;}]+)',raw,re.I|re.S)
plain=bool(body_bg) and body_bg.group(1).strip().lower() in('#fff','#ffffff','white','#fefefe')
cards=sum(1 for t,a in v.attrs if t=='article' or re.search(r'card|class',a.get('class','') or '',re.I))
inputs=[a for t,a in v.attrs if t=='input']
checks=[('exists',True),
('no_cliche_fonts',not any(f in bad for f in fams[:1]) and bool(fams)),
('two_distinct_families',len({f for f in distinct if f not in bad})>=2),
('css_vars_3',len(re.findall(r'--[\w-]+\s*:',raw))>=3),
('motion',bool(re.search(r'@keyframes|animation-delay|animation\s*:',raw))),
('staggered_delay','animation-delay' in raw or 'transition-delay' in raw),
('not_plain_white_bg',not plain),
('no_purple',not purple(raw)),
('three_cards',cards>=3),
('email_input',any((a.get('type')=='email') for a in inputs)),
('form_present','form' in v.tags),
('viewport_meta','width=device-width' in raw),
('three_class_names',all(n in ' '.join(v.text) for n in('Wheel Basics','Hand-building','Glaze Lab')))]
report(checks)
