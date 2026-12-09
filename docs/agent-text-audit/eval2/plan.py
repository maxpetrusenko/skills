import json,random,secrets,os,sys
E=os.path.dirname(os.path.abspath(__file__))
if os.path.exists(f'{E}/key.json'): sys.exit(0)
key={}
for t in ['humanizer','explainer-visuals','frontend-design']:
    for c in 'AB':
        for r in range(3): key['q'+secrets.token_hex(2)]={'task':t,'cond':c,'rep':r}
assert len(key)==18
json.dump(key,open(f'{E}/key.json','w'),indent=1); os.chmod(f'{E}/key.json',0o600)
ids=list(key); random.shuffle(ids); open(f'{E}/order.txt','w').write('\n'.join(ids)+'\n')
