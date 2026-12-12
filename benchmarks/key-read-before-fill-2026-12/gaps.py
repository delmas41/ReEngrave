import json,collections,sys
sys.path.insert(0,"/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af4680eed49ced522")
from tools.omr.staged import key_object as KO
from tools.omr.staged.adjudicators import header as H
from tools.omr.staged import key_header_ink as KH
class R:
    def __init__(s,o): s.value=o['value']; s.detail=o['detail']; s.id=o['id']
def dev(clef,k,st):
    e=KO.expected_step(clef,'b',k)
    if e is None: return None
    lo,hi=e-1.25,e
    return 0.0 if lo<=st<=hi else round(min(abs(st-lo),abs(st-hi)),2)
for plate in ('litolff','brahms'):
    d=json.load(open('%s_key.json'%plate))
    V=collections.defaultdict(list)
    for v in d['verdicts']: V[(v['subject'],v['quantity'])].append(v)
    mk=collections.defaultdict(list); ko={}; sp={}
    for o in d['observations']:
        if o['quantity']=='keysig_marker': mk[o['subject']].append(R(o))
        if o['quantity']=='claimed_area' and o['frame']=='cell:0' and (o.get('detail') or {}).get('key_object'): ko[o['subject']]=o['detail']['key_object']; sp[o['subject']]=o['detail'].get('space_page_px')
    stats=collections.Counter(); rows=[]
    for (s,q),vs in V.items():
        if q!='key_signature': continue
        fin=[v for v in vs if v['outcome']=='decided']; fv=fin[-1]['value'] if fin else None
        clef=(V.get((s,'clef')) or [{}])[0].get('value')
        if not mk[s]: continue
        space=mk[s][0].detail.get('cell_staff_space') or 0
        f,why,det=H._marker_run(tuple(mk[s]),space,clef)
        if f is None or why!='markers': continue
        r=KH.raise_count(ko.get(s),abs(f))
        if r['slots'] is None: continue
        k_=ko[s]; pcs=sorted(k_['read_pieces'],key=lambda p:p['cx']); pitch=k_.get('pitch_spaces'); spc=sp[s]
        out=[]
        for k in range(abs(f)+1,r['slots']+1):
            p=pcs[k-1]; g=(p['cx']-pcs[k-2]['cx'])/spc/pitch if k>=2 else None
            out.append((k,p.get('shape'),p['step'],dev(clef,k,p['step']) if f<0 else None,round(g,2) if g else None,p.get('h')))
        right=(fv==(-1 if f<0 else 1)*r['slots'])
        rows.append((plate,s,clef,f,r['slots'],fv,right,out))
    for r in rows:
        if not r[6] or any((o[3] or 0)>0.6 or (o[4] and abs(o[4]-1)>0.35) for o in r[7]): print(r)
    print(plate,'raises',len(rows),'right',sum(r[6] for r in rows))
    gs=sorted(o[4] for r in rows if r[6] for o in r[7] if o[4]); print('right gaps',gs[:5],gs[-8:])
