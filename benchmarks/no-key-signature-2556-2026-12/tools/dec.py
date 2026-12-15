import json,sys
def load(n): return json.load(open(n+'.json'))
def row(d,p,s,i):
    v=d['staves']['staff/%d/%d/%d'%(p,s,i)]; ver=v['ver']; k=ver.get('key_signature') or {}
    inst=(ver.get('instrument') or {}).get('value'); inm=inst.get('name') if isinstance(inst,dict) else None
    det=k.get('detail') or {}
    return dict(p=p,s=s,i=i,inst=inm,clef=(ver.get('clef') or {}).get('value'),outcome=k.get('outcome'),value=k.get('value'),reason=k.get('reason'),nmark=len(v['markers']),det=det,used=k.get('used'))
def show(n,L):
    d=load(n)
    for t in L:
        r=row(d,*t); print('%s %d/%d/%d %-8s %-6s %-9s %-4s %-26s mk=%d'%(n,r['p'],r['s'],r['i'],r['inst'],r['clef'],r['outcome'],r['value'],r['reason'],r['nmark']))
if __name__=='__main__':
    TC=[(136,0,6),(136,0,7),(136,0,8),(136,0,11),(142,0,4)]+[(142,1,i) for i in (6,7,8,11)]+[(p,s,i) for p in (143,144) for s in (0,1) for i in (2,3,4,7)]+[(145,0,i) for i in (6,7,8,11)]
    show('tchai',TC)
    M=json.load(open('mahler_seed.json')); show('mahler',[tuple(t) for t in M])
