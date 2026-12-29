import sys; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; sys.path.insert(0,L); from both import *
k3=lambda k:'accent' if k=='accent' else 'dot'
def owners(d):
    """mark -> his note, where the count forces it: in one printed column, as many marks as notes he gave one, taken in order down the page"""
    own={}
    for kd in('accent','dot'):
        M=sorted([q for q in d['marks'] if q['kind']!='trill' and k3(q['kind'])==kd],key=lambda q:q['cx']); used=set()
        for q in M:
            if id(q) in used: continue
            col=[z for z in M if abs(z['cx']-q['cx'])<1.1*d['sp'] and abs(sysof(d,z)-sysof(d,q))<.5]; [used.add(id(z)) for z in col]
            s=sysof(d,q); N=[e for e in d['ev'] if e['key'][0]==s and abs(e['X']-np_med(col))<1.1*d['sp']]
            H=[(e,his(d,e,q['kind'])) for e in N]
            if any(h is None for _,h in H): continue
            W=sorted([e for e,h in H if h],key=lambda e:(e['T']+e['B'])/2); col.sort(key=lambda z:z['cy'])
            if len(W)==len(col) and len({e['key'][1] for e in W})==len(W):
                for z,e in zip(col,W): own[id(z)]=e
    return own
def np_med(c): v=sorted(z['cx'] for z in c); return v[len(v)//2]
def sysof(d,q):
    return min(d['staves'],key=lambda k:min(abs(q['cy']-v) for v in d['staves'][k]))[0]
def gather_rows():
    out=[]
    for a in T:
        d=load(*a); own=owners(d); P=pairs(d); amb={id(q) for q,_,_ in P}; plain=[]
        for q in d['marks']:                              # marks with a note on one side only: their owner is not in question
            if q['kind']=='trill' or id(q) in amb: continue
            s=NB.seats_of(dict(q,arch=None),d['ev'],d['sp'])
            if s: plain.append((q,s[0][2],s[0][1][2],ink(q,s[0][2],s[0][1][2],d['sp'])))
        for q,u,o in P:
            hu,ho=his(d,u[2],q['kind']),his(d,o[2],q['kind']); w='u' if (hu,ho)==(True,False) else 'o' if (hu,ho)==(False,True) else None; how='only one has it'
            if w is None and id(q) in own: e=own[id(q)]; w='u' if e is u[2] else 'o' if e is o[2] else None; how='count'
            same=lambda z,s: k3(z['kind'])==k3(q['kind'])
            colp=[(ov,e,g) for z,e,ov,g in plain if same(z,0) and abs(z['cx']-q['cx'])<1.1*d['sp'] and sysof(d,z)==sysof(d,q)]
            rowp=[(ov,e['key'],round(g,2),int(z['cx'])) for z,e,ov,g in plain if same(z,0) and abs(z['cy']-q['cy'])<.35*d['sp'] and e['key'][:2] in(u[2]['key'][:2],o[2]['key'][:2])]
            out.append(dict(a=a,q=q,u=u,o=o,w=w,how=how,gu=ink(q,u[2],True,d['sp']),go=ink(q,o[2],False,d['sp']),su=side(u[2],True),so=side(o[2],False),ku=u[2]['key'],ko=o[2]['key'],col=colp,row=rowp,sp=d['sp']))
    return out
def rule(n,r):
    if n=='nearest as now (cost)': return 'u' if r['u'][0]<=r['o'][0] else 'o'
    if n=='nearest head ink': return 'u' if r['gu']<=r['go'] else 'o'
    if n=='head side alone': return None if r['su']==r['so'] else 'u' if (r['su'] or r['so'] is False) else 'o'
    if n=='head side, then ink': return rule('head side alone',r) or rule('nearest head ink',r)
    if n=='staff below': return 'u'
    if n=='column pattern alone':                         # the plain marks of the column all on one side of their notes
        s={ov for ov,_,_ in r['col']}; return None if len(s)!=1 else 'u' if s=={True} else 'o'
    if n=='column, head side only':                       # ... of notes stemmed like the note asked about
        v=collections.Counter()
        for ov,e,g in r['col']:
            if ov and side(e,True)==r['su'] and r['su'] is not None: v['u']+=1
            if not ov and side(e,False)==r['so'] and r['so'] is not None: v['o']+=1
        return None if v['u']==v['o'] else 'u' if v['u']>v['o'] else 'o'
    if n=='row pattern alone':
        v=collections.Counter('u' if ov and k[:2]==r['ku'][:2] else 'o' if not ov and k[:2]==r['ko'][:2] else '-' for ov,k,g,x in r['row']); return None if v['u']==v['o'] else 'u' if v['u']>v['o'] else 'o'
R=['nearest as now (cost)','nearest head ink','head side alone','head side, then ink','staff below','column pattern alone','column, head side only','row pattern alone']
if __name__=='__main__':
    rows=gather_rows(); pickle.dump(rows,open(L+'both2_rows.pkl','wb'))
    for kd in('accent','dot'):
        A=[r for r in rows if k3(r['q']['kind'])==kd]; S=[r for r in A if r['w']]
        print('==',kd,'both sides',len(A),'told',len(S),collections.Counter((r['how'],r['w']) for r in S))
        for n in R:
            c=collections.Counter(); bad=[]
            for r in S:
                x=rule(n,r); c['none' if x is None else 'right' if x==r['w'] else 'WRONG']+=1
                if x and x!=r['w']: bad.append(r)
            print('   %-24s'%n,'right',c['right'],'wrong',c['WRONG'],'no answer',c['none'])
    print('\nclose ones (inks within .3):')
    for r in rows:
        if abs(r['gu']-r['go'])<=.3: print(r['a'],k3(r['q']['kind']),[int(v) for v in r['q']['b']],'HIS',r['w'],r['how'] if r['w'] else '','| under',r['ku'],'%.2f'%r['gu'],r['su'],r['u'][1][0],'| over',r['ko'],'%.2f'%r['go'],r['so'],r['o'][1][0],'| col',[(('over' if o else 'under'),e['key'][1],round(g,2)) for o,e,g in r['col']],'| row',[(('over' if o else 'under'),k[1],g,x) for o,k,g,x in r['row']][:5])
