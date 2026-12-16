import json,sys,collections
d=json.load(open(sys.argv[1])); pages=sys.argv[2].split(',')
r=d['record']
gb={o['subject']:o for o in r['observations'] if o['quantity']=='glyph_box'}
asp={o['subject']:o for o in r['observations'] if o['quantity']=='accidental_staff_position'}
acc={v['subject']:v for v in r['verdicts'] if v['quantity']=='accidental'}
pit={v['subject']:v for v in r['verdicts'] if v['quantity']=='pitch'}
c=collections.Counter(); ex=collections.defaultdict(list)
for v in r['verdicts']:
    if v['quantity']=='accidental_owner' and v['outcome']=='decided':
        s=v['subject']; h=v['value']
        if s.split('/')[1] not in pages: continue
        sign=(asp.get(s,{}).get('detail') or {}).get('alteration')
        a=acc.get(h)
        k=(sign, a and a['value'], a and a['reason'])
        c[k]+=1; ex[k].append((s,h,pit.get(h,{}).get('value')))
for k,n in c.most_common(): print(k,n, ex[k][:2])
