"""steps A, B, C of the coordinator, each ALONE, on every accent / dot / wedge with a note on both sides; stems from ink"""
import sys; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; sys.path.insert(0,L); from both2 import *
def onepart(d,e):
    """no sign of two parts on this note's staff in its bar: no note with stems both ways, no two notes at one place with stems opposite"""
    C=[x for x in d['ev'] if x['key']==e['key']]
    return not any(x['up'] and x['dn'] for x in C) and not any(x is not y and abs(x['X']-y['X'])<.8*d['sp'] and bool(x['up'])!=bool(y['up']) and bool(x['dn'])!=bool(y['dn']) for x in C for y in C)
def longstem(e): st=e['up'] or e['dn']; return bool(st) and len(e['bs'])>1 and st[0]>4.5          # his 2026-10-10 chord on a long stem; OURS: the 4.5
def A(d,q,u,o):
    r=[]
    for e,over in((u[2],True),(o[2],False)): r.append(side(e,over) is False and onepart(d,e) and not longstem(e))
    return None if r[0]==r[1] else 'o' if r[0] else 'u'
def B(d,q,u,o):
    for t in d['marks']:
        if t['kind']=='trill' and abs(t['cx']-q['cx'])<1.3*d['sp'] and q['cy']<t['cy']<u[2]['T']: return 'o'
    return None
def plainlist(d):
    out=[]
    for q in d['marks']:
        if q['kind']=='trill': continue
        s=NB.seats_of(dict(q,arch=None),d['ev'],d['sp']); u=next((t for t in s if t[1][2]),None); o=next((t for t in s if not t[1][2] and (u is None or t[2] is not u[2])),None)
        if s and not(u and o and abs(u[0]-o[0])<=.2): out.append((q,s[0][2],s[0][1][2]))
    return out
def C(d,q,u,o,PL,wide):
    v=collections.Counter()
    for z,e,over in PL:
        if z is q or k3(z['kind'])!=k3(q['kind']) or e['key'][0]!=u[2]['key'][0]: continue
        dx=abs(z['cx']-q['cx'])/d['sp']; near=dx<1.1 if not wide else abs(e['key'][2]-u[2]['key'][2])<=1 
        if not near: continue
        for c,ov,w in((u[2],True,'u'),(o[2],False,'o')):
            if side(c,ov) is None or side(e,over) is None or bool(c['up'])!=bool(e['up']): continue        # the same stem direction as this candidate
            v[w]+=1 if ov==over else -1
    return None if v['u']==v['o'] else 'u' if v['u']>v['o'] else 'o'
if __name__=='__main__':
    S=[]
    for a in T:
        d=load(*a); own=owners(d); PL=plainlist(d)
        for q,u,o in pairs(d):
            hu,ho=his(d,u[2],q['kind']),his(d,o[2],q['kind']); w='u' if (hu,ho)==(True,False) else 'o' if (hu,ho)==(False,True) else None
            if w is None and id(q) in own: e=own[id(q)]; w='u' if e is u[2] else 'o' if e is o[2] else None
            S.append(dict(a=a,q=q,k=k3(q['kind']),w=w,tie=abs(u[0]-o[0])<=.2,u=u,o=o,A=A(d,q,u,o),B=B(d,q,u,o),C1=C(d,q,u,o,PL,False),C2=C(d,q,u,o,PL,True),N='u' if u[0]<=o[0] else 'o'))
    for k in('accent','dot'):
        for t in(False,True):
            Z=[s for s in S if s['k']==k and s['tie']==t]; print('==',k,'about as near' if t else 'one plainly nearer',len(Z),'his answer known for',sum(s['w'] is not None for s in Z))
            for n,nm in(('A','A stem side refused'),('B','B outside a tr'),('C1','C same stem, same printed column'),('C2','C same stem, this bar and those beside it'),('N','D nearest')):
                c=collections.Counter('says nothing' if s[n] is None else 'not told by him' if s['w'] is None else 'right' if s[n]==s['w'] else 'WRONG' for s in Z); print('   %-44s'%nm,dict(c))
                for s in Z:
                    if s['w'] and s[n] and s[n]!=s['w'] and n!='N': print('        WRONG',s['a'],[int(v) for v in s['q']['b']],'his',(s['u'] if s['w']=='u' else s['o'])[2]['key'],'gaps %.2f / %.2f'%(s['u'][0],s['o'][0]),'stems u',s['u'][2]['up'] and 'up',s['u'][2]['dn'] and 'dn','o',s['o'][2]['up'] and 'up',s['o'][2]['dn'] and 'dn')
    print('the ties:'); 
    for s in S:
        if s['tie']: print('  ',s['a'],s['k'],[int(v) for v in s['q']['b']],'his',s['w'],{n:s[n] for n in('A','B','C1','C2','N')},'under',s['u'][2]['key'],'over',s['o'][2]['key'])
    print('A decides against nearest:',[(s['a'],[int(v) for v in s['q']['b']],s['k'],s['w'],s['A']) for s in S if s['A'] and s['A']!=s['N']])
