"""the wired binder on every saved page, refusals of the night's records in: owners against his, near ties, what moves"""
import sys,glob; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; sys.path.insert(0,L); from both2 import *
from tools.omr.staged.adjudicators import note_mark_binding as AB
REF=pickle.load(open(L+'refused.pkl','rb')); PG=sorted((f.split('.')[-3],int(f.split('.')[-2][1:])) for f in glob.glob(L+'both.*.pkl')); c=collections.Counter()
for a in PG:
    d=load(*a); ev=d['ev']; own=owners(d)
    cols={str(i):{k:e.get(k) for k in('heads','up','dn')} for i,e in enumerate(ev)}
    rows=[dict(row='o%d'%i,kind=q['kind'],detail=dict(mark=i,bbox_page_px=list(q['b']),point=q['point'],standing='READ')) for i,q in enumerate(d['marks'])]
    ALL=AB.bind_page(rows,cols,d['sp'],lambda k:(a[0],k) in REF)
    for q,m in zip(d['marks'],ALL):
        c[(k3(q['kind']) if q['kind']!='trill' else 'trill',m['status'])]+=1; e=own.get(id(q)); n=m.get('note'); k=q['kind']
        h=None if n is None or k=='trill' else his(d,ev[n],k)
        if e is not None: ok=n==e['i']; c[('OWNER '+k3(k),'right' if ok else 'WRONG')]+=1; ok or print('  WRONG',a,k,[int(v) for v in q['b']],'got',n if n is None else ev[n]['key'],m['status'],'his',e['key'])
        elif h is not None: c[('note wears it in his truth '+k3(k),h)]+=1
        if e is None and h is False: j=d['J'][(a[0],a[1])+ev[n]['key']]; print('  HE HAS NONE',a,k,[int(v) for v in q['b']],m['status'],ev[n]['key'],'on beat',ev[n]['on'],j['name'],j['bar'],'|',j['ev'],'|',j['m'],'| gap',m['gap'],m['zone'],'over' if m['over'] else 'under')
        if m.get('either_or') is not None and k=='accent': print('     column',[(round(z['gap'],2),'over' if z['over'] else 'under') for z in ALL if z['kind']=='accent' and z is not m and z.get('note') is not None and abs(z['box'][0]-m['box'][0])<30 and ev[z['note']]['key'][0]==ev[n]['key'][0]])
        if m.get('either_or') is not None or k=='accent' and len(m.get('others')or())and abs(m['gap']-0)<9 and False: c['doubtful']+=1; print('  DOUBTFUL',a,[int(v) for v in q['b']],'->',ev[n]['key'],'his' if e is not None and n==e['i'] or h else 'HE HAS NONE THERE' if h is False or e is not None else 'not told','or',ev[m['either_or']]['key'],his(d,ev[m['either_or']],k),m['others'][:1],m['gap'])
for k,v in sorted(c.items(),key=str): print(k,v)
print(len(PG),'pages')
