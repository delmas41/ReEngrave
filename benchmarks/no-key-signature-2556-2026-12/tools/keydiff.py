import json,sys
a=json.load(open(sys.argv[1]+'/keys.json')); b=json.load(open(sys.argv[2]+'/keys.json'))
def idx(d): return {k.rsplit('|',1)[0]:v for k,v in d.items()}
a,b=idx(a),idx(b); n=0
for k in sorted(a):
    if a[k][:3]!=b.get(k,[None]*3)[:3]:
        n+=1; print(k,a[k][:3],'->',b[k][:3], [x['why'] for x in ((b[k][4] or {}).get('own_signs_refused') or [])])
print('changed',n,'of',len(a))
