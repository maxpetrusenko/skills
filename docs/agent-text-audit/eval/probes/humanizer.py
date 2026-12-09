import sys,re,os,hashlib; sys.path.insert(0,os.path.dirname(__file__)); from common import *
wd=sys.argv[1]; p=os.path.join(wd,'draft.md')
orig=open(os.path.join(os.path.dirname(__file__),'..','fixtures','humanizer','draft.md')).read()
t=open(p).read() if os.path.exists(p) else ''
low=t.lower(); words=len(t.split()); ow=len(orig.split())
banned=['delve','tapestry','testament','pivotal','landscape','underscore','seamless','leverage','vibrant','game-changer','boasts','empower','paving the way']
sent_start=re.search(r'(^|[.!?]\s+|\n)\s*(additionally|moreover|furthermore|in conclusion)\b',low)
checks=[('changed',t.strip()!=orig.strip() and len(t)>200),
('no_banned_words',not any(b in low for b in banned)),
('no_em_dash','—' not in t),
('fact_42',"42%" in t),('fact_date','March 14' in t),('fact_name','Dana Ruiz' in t),('fact_money','$1.2 million' in t or '$1.2M' in t),('fact_city','Lisbon' in t),('fact_17','17 stores' in t or 'seventeen' in low),('fact_240','240' in t),
('length_70_130',0.7*ow<=words<=1.3*ow),
('no_not_just',not re.search(r'not (just|only|merely)\b.{0,60}\b(but|it)',low)),
('no_transition_openers',not sent_start),
('no_chatbot_closer',not re.search(r"hope this helps|let me know|i can expand|would you like",low)),
('no_emoji',not EMOJI.search(t))]
report(checks)
