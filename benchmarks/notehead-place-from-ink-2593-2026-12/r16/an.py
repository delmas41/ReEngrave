import pickle, collections, re, sys
rows=pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/r16/dry/groups.pkl','rb'))
def lo(p):
    m=re.match(r"([A-G])[#b\-+x]*(-?\d+)",p or ""); return m.group(1)+m.group(2) if m else None
def dia(p):
    l=lo(p); return None if not l else "CDEFGAB".index(l[0])+7*int(l[1:])
TOL=float(sys.argv[1]) if len(sys.argv)>1 else 1.5
c=collections.Counter(); ex=collections.defaultdict(list)
for r in rows:
    m=r['members']; w=[x for x in m if 'on' in x]
    if len(w)!=1: c[(r['plate'],'not one written')]+=1; continue
    w=w[0]; others=[x for x in m if x is not w]
    outs=[x['outline'] for x in m]
    if any(o is None for o in outs): same='no outline'
    else: same='one ink' if all(abs(o[0]-outs[0][0])<=TOL and abs(o[1]-outs[0][1])<=TOL for o in outs) else 'two inks'
    steps=set(int(x['from_ink']) for x in m if x['from_ink'] is not None and not x['cands'] and x['box_disagrees'] is None)
    # every member's ink reading that passed (plain or disagreeing with its own box)
    passed=set(int(x['from_ink']) for x in m if x['from_ink'] is not None)
    v=w['on']['verdict']; tr=w['on']['truth']
    today='right' if v=='right' else ('wrong' if v=='wrong' else 'unscored')
    if same!='one ink':
        c[(r['plate'],same,'as today',today)]+=1; ex[(r['plate'],same,today)].append((w['s'],[x['s'] for x in others],w['on']['where'],w['on']['pitch'],tr)); continue
    if len(passed)!=1:
        c[(r['plate'],'one ink','ink cannot say (%d readings)'%len(passed),today)]+=1; ex[(r['plate'],'cannot',today)].append((w['s'],w['on']['where'],w['on']['pitch'],tr,[(x['s'],x['from_ink'],x['cands'],x['near']) for x in m])); continue
    rs=passed.pop()
    if w['wstep'] is None or rs==w['wstep']:
        c[(r['plate'],'one ink','same step',today)]+=1; continue
    nd=dia(w['on']['pitch'])+(w['wstep']-rs)
    after='right' if tr and dia(tr)==nd else ('wrong' if tr else 'unscored')
    c[(r['plate'],'one ink','MOVES',today,'->',after)]+=1; ex[(r['plate'],'moves',today,after)].append((w['s'],w['on']['where'],w['on']['pitch'],w['on']['blue'],tr,w['wstep'],rs,[(x['s'],x['from_ink'],x['cands'],x['box_disagrees']) for x in m]))
for k,v in sorted(c.items()): print(k,v)
pickle.dump(ex,open('/private/tmp/claude-501/s/939606582134/scratchpad/r16/dry/ex.pkl','wb'))
for k in sorted(ex):
    if 'moves' in k or ('cannot' in k and k[2]=='wrong'):
        print(k); [print('   ',e) for e in ex[k][:12]]
