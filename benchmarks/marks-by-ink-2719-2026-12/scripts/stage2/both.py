"""every accent, dot and wedge with a note on both sides, whose it is in his truth, and what each rule says"""
import sys,pickle,collections,re; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'
from tools.omr.staged import note_mark_binding as NB
T=[('bra',p) for p in(1,4,5,14,19,25)]+[('lit',p) for p in(1,2,3,5,7,8,9)]
FIX={('bra',5,1,11,2):'accent@1.5',('bra',5,0,8,5):'accent@1.5',('bra',5,0,8,6):'accent@1.5'}     # his looks of 2026-12-29: viola 89, timpani 84 and 85 have none
WORD=dict(accent=('accent',),staccato=('staccato','staccatissimo'),staccatissimo=('staccato','staccatissimo'))
def load(pl,p):
    d=pickle.load(open(L+'both.%s.p%d.pkl'%(pl,p),'rb'))
    for k,w in FIX.items():
        if k in d['J']: d['J'][k]['m']=' '.join(t for t in (d['J'][k]['m'] or '').split() if t!=w)
    d['pl'],d['p']=pl,p
    # each note's own staff (most of its heads' keys; then the staff whose lines are nearer), its bar and its place in the bar
    cell=collections.defaultdict(list)
    for i,e in enumerate(d['ev']):
        n=collections.Counter(tuple(int(t) for t in m.split('/')[2:5]) for h in e['heads'] for m in h['members'])
        y=(e['T']+e['B'])/2; far=lambda k:min(abs(y-v) for v in d['staves'].get(k[:2],[1e9])); e['i']=i; e['key']=max(n,key=lambda k:(n[k],-far(k))); cell[e['key']].append(e)
    for k,es in cell.items():
        es.sort(key=lambda e:e['X']); g=[]
        for e in es:
            if g and e['X']-g[-1][0]['X']<.8*d['sp']: g[-1].append(e)
            else: g.append([e])
        j=d['J'].get((pl,p)+k); ons=[]; 
        if j and j['ev'] and 'R'!=j['ev'].strip() and '||' not in j['ev']:
            t=0.
            for w in j['ev'].split():
                m=re.match(r'(.+)/(\d+)(\.*)(?:\*(\d+))?',w)
                if not m: ons=None; break
                v=4./int(m[2]); v*={0:1,1:1.5,2:1.75}[len(m[3])]
                for _ in range(int(m[4] or 1)):
                    if m[1]!='r': ons.append(round(t,3))
                    t+=v
        for q,c in enumerate(g):
            for e in c: e['on']=ons[q] if ons and len(ons)==len(g) else None
    return d
def his(d,e,kind):
    """True/False: he has this kind on this note; None: not told"""
    j=d['J'].get((d['pl'],d['p'])+e['key'])
    if not j or not j['marks']: return None
    ts=[t.split('@') for t in (j['m'] or '').split() if '@' in t]; at=[float(b) for w,b in ts if w in WORD[kind]]
    if not at: return False
    return None if e['on'] is None else any(abs(b-e['on'])<.02 for b in at)
def side(e,over):
    """is the mark on this note's head side?  over: the mark stands over the note.  None: no stem or two"""
    if bool(e['up'])==bool(e['dn']): return None
    return over==bool(e['dn'])
def pairs(d,reach=None):
    out=[]
    for q in d['marks']:
        if q['kind']=='trill': continue
        s=NB.seats_of(dict(q,arch=None),d['ev'],d['sp'])
        u=next((t for t in s if t[1][2]),None); o=next((t for t in s if not t[1][2] and (u is None or t[2] is not u[2])),None)      # u: the note under the mark
        if u and o: out.append((q,u,o))
    return out
def ink(q,e,over,sp):
    """mark to the note's nearest HEAD ink, spaces"""
    return ((e['T']-q['b'][3]) if over else (q['b'][1]-e['B']))/sp
if __name__=='__main__':
    R=collections.defaultdict(collections.Counter); rows=[]
    for a in T:
        d=load(*a)
        # the column's pattern: marks of the kind at one x whose owner is plain (one side only)
        P=pairs(d); two={id(q) for q,_,_ in P}
        for q,u,o in P:
            hu,ho=his(d,u[2],q['kind']),his(d,o[2],q['kind']); gu,go=ink(q,u[2],True,d['sp']),ink(q,o[2],False,d['sp']); su,so=side(u[2],True),side(o[2],False)
            rows.append(dict(a=a,q=q,u=u,o=o,hu=hu,ho=ho,gu=gu,go=go,su=su,so=so,ku=u[2]['key'],ko=o[2]['key'],d=d))
    pickle.dump([{k:v for k,v in r.items() if k!='d'} for r in rows],open(L+'both_rows.pkl','wb'))
    k3=lambda k:'accent' if k=='accent' else 'dot/wedge'
    print('with a note both sides',collections.Counter((r['a'][0],k3(r['q']['kind'])) for r in rows)); print('his answer (under,over)',collections.Counter((k3(r['q']['kind']),r['hu'],r['ho']) for r in rows))
    def rule(n,r):
        if n=='nearest head ink': return 'u' if r['gu']<=r['go'] else 'o'
        if n=='nearest now (cost)': return 'u' if r['u'][0]<=r['o'][0] else 'o'
        if n=='head side, else none': return None if r['su']==r['so'] else 'u' if (r['su'] or r['so'] is False) else 'o'
        if n=='head side, then ink': x=rule('head side, else none',r); return x or rule('nearest head ink',r)
        if n=='staff below': return 'u'
    for kd in('accent','dot/wedge'):
        S=[r for r in rows if k3(r['q']['kind'])==kd and (r['hu'],r['ho']) in((True,False),(False,True))]
        print(kd,'told by his truth:',len(S))
        for n in('nearest now (cost)','nearest head ink','head side, else none','head side, then ink','staff below'):
            c=collections.Counter(); bad=[]
            for r in S:
                x=rule(n,r); w='u' if r['hu'] else 'o'; c['none' if x is None else 'right' if x==w else 'WRONG']+=1
                if x and x!=w: bad.append(r)
            print('   %-22s'%n,dict(c)); 
            for r in bad[:14]: print('        ',r['a'],[int(v) for v in r['q']['b']],'his',r['ku'] if r['hu'] else r['ko'],'under',r['ku'],'gap %.2f side %s'%(r['gu'],r['su']),'| over',r['ko'],'gap %.2f side %s'%(r['go'],r['so']))
