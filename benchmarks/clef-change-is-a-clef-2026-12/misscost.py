import json, collections
MISS = [('2/1/12',3099,'bass'),('3/0/3',4600,'bass'),('3/0/3',4820,'tenor'),('3/0/12',4823,'tenor'),('4/1/3',4018,'bass'),('6/1/3',1150,'bass'),
        ('8/1/3',2572,'bass'),('11/1/3',3334,'bass'),('19/0/12',2486,'bass'),('26/1/5',4044,'treble')]
sym=json.load(open('/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261210-night/compare/rank/brahms.tag-all.symbols.json'))
d=json.load(open('bra_ext.json'))
clefid={x['id']:x['value'] for x in d['clef']}; claimid={x['id']:x['detail'].get('kind') for x in d['claims']}
claims=collections.defaultdict(list)
for c in d['claims']:
    if c['detail'].get('change'): claims[c['subject'].replace('staff/','')].append(c['value'][0])
tot=collections.Counter()
for st,x,k in MISS:
    nxt=min([cx for cx in claims[st] if cx > x+30] + [m[1] for m in MISS if m[0]==st and m[1]>x] + [1e9])
    hs=[h for h in sym['hosts'] if '/'.join(h['rg'].split('/')[1:4])==st and h['kind']=='note' and x-10 <= h['cx'] < nxt]
    c=collections.Counter()
    for h in hs:
        v=d['pitch'].get(h['rg']); used=None
        for b in (v[2] if v else []) or []:
            if b in clefid: used=clefid[b]; break
            if b in claimid: used=claimid[b]; break
        onink = h['cx'] < x + 50
        tag=('on_clef_ink' if onink else ('right' if used==k else 'wrong_clef'), 'blue' if h['blue'] else 'plain')
        c[tag]+=1; tot[tag]+=1
    print(st, x, k, 'next', nxt if nxt<1e9 else 'end', dict(c))
print('TOTAL', dict(tot))
