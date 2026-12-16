from emu import *
B={b['cell']:b for b in C['bars']}
def ex(c): return sum(float(x) for x in (B[c].get('extra_rests') or []))
def addsup(r,c):
    if r is None: return False
    t=B[c]['target']; return all(s is not None and abs(s+ex(c)-t)<1e-6 for s in r[1])
out={}
for c,b in B.items():
    e=ev.get(c)
    if not e: continue
    allg=[g_ for x in e['value']['events'] for g_ in x['glyphs']]
    drop={g_ for g_ in allg if other_owned(c,g_)}
    if not drop: continue
    base=emulate(c,set()); new=emulate(c,drop)
    changed = (base is None) or (new is None) or base[0]!=new[0] or (base[2] is not None and new[2] is not None and [sorted(set(v)-drop) for v in base[2]]!=new[2])
    out[c]=dict(g=(b.get('group') or '-')[:1],state=b['state'],name=b['name'],page=b['page'],drop=sorted(drop),base=base,new=new,changed=changed,
                 now_ok=(b['state']=='adds_up'),new_ok=addsup(new,c),voices_now=(vo.get(c) or {}).get('reason'))
json.dump(out,open('run4.json','w'),default=str)
cnt=collections.Counter()
for c,r in out.items():
    cnt[(r['g'],'changed' if r['changed'] else 'same','now_ok' if r['now_ok'] else 'not_ok','new_ok' if r['new_ok'] else 'new_not')]+=1
for k,v in sorted(cnt.items()): print(v,k)
