import json,collections,sys
sys.path.insert(0,"/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af4680eed49ced522")
from tools.omr.staged import key_object as KO
FLATC={"keyFlat","accidentalFlat"}; SHARPC={"keySharp","accidentalSharp"}
TOL=0.6; SLOT=0.5
def fitsd(clef,acc,k,st):
    e=KO.expected_step(clef,acc,k)
    if e is None: return None
    lo,hi=(e-KO.ANCHOR_OFFSET_STEPS["flat"],e) if acc=="b" else (e,e)
    return 0.0 if lo<=st<=hi else min(abs(st-lo),abs(st-hi))
def fitok(clef,acc,k,st):
    v=fitsd(clef,acc,k,st); return v is not None and v<=TOL
def ordinal_read(marks,clef,space,pitch,N):
    """marks: list of (detector_class, x canonical, step). returns (fifths, why, info)"""
    if not marks or not clef or not space or not N: return None,"no_input",{}
    ms=sorted([m for m in marks if m[2] is not None],key=lambda m:m[1])
    if not ms: return None,"no_step",{}
    # clusters (one slot)
    cl=[[ms[0]]]
    for m in ms[1:]:
        if m[1]-cl[-1][-1][1]>SLOT*space: cl.append([m])
        else: cl[-1].append(m)
    out={}
    for acc,C in (("b",FLATC),("#",SHARPC)):
        # every cluster must hold a box the detector classed of this kind
        if not all(any(m[0] in C or m[3]==("keyFlat" if acc=="b" else "keySharp") for m in c) for c in cl): continue
        ords=[]
        x1=sum(m[1] for m in cl[0])/len(cl[0])
        ok=True
        for i,c in enumerate(cl):
            xc=sum(m[1] for m in c)/len(c)
            if i==0:
                cand=[k for k in range(1,N+1) if any(fitok(clef,acc,k,m[2]) for m in c)]
                if not cand: ok=False;break
                if 1 not in cand: ok=False;break
                k=1
            else:
                d=(xc-x1)/space/pitch
                cand=[k for k in range(ords[-1]+1,N+1) if abs((k-ords[0])-d)<=0.6 and any(fitok(clef,acc,k,m[2]) for m in c)]
                if len(cand)!=1: ok=False;break
                k=cand[0]
            ords.append(k)
        if ok: out[acc]=ords
    if len(out)!=1: return None,("both_kinds" if len(out)==2 else "no_order_fits"),{"out":out}
    acc,ords=next(iter(out.items()))
    n=ords[-1]
    return (-n if acc=="b" else n),"last_sign_ordinal",{"ords":ords}
def run(plate):
    d=json.load(open('%s_key.json'%plate))
    V=collections.defaultdict(list)
    for v in d['verdicts']: V[(v['subject'],v['quantity'])].append(v)
    mk=collections.defaultdict(list); ko={}
    for o in d['observations']:
        if o['quantity']=='keysig_marker': mk[o['subject']].append(o)
        if o['quantity']=='claimed_area' and o['frame']=='cell:0' and (o.get('detail') or {}).get('key_object'): ko[o['subject']]=o['detail']['key_object']
    J=[h for h in json.load(open('../c/joined_%s.json'%plate)) if h['kind']=='note' and h['rule']=='fill_part_key']
    notes=collections.Counter('staff/'+'/'.join(h['rg'].split('/')[1:4]) for h in J)
    res=collections.Counter(); gain=0; rows=[]
    for (s,q),vs in V.items():
        if q!='key_signature': continue
        adj=[v for v in vs if v['decider']=='adjudicate_key_signature'][0]
        final=[v for v in vs if v['outcome']=='decided']
        fv=final[-1]['value'] if final else None
        clef=(V.get((s,'clef')) or [{}])[0].get('value')
        k=ko.get(s) or {}
        marks=[(m['detail'].get('detector_class'),m['detail']['x'],m['detail'].get('step'),m['value']) for m in mk[s]]
        space=(mk[s][0]['detail'].get('cell_staff_space') if mk[s] else None)
        new,why,info=ordinal_read(marks,clef,space,k.get('pitch_spaces') or 1.0,k.get('system_count'))
        old=adj['value'] if adj['outcome']=='decided' else None
        if new is not None:
            own=k.get('own_slots'); n_sys=k.get('system_count')
            if isinstance(own,int) and own>abs(new) and own<=(n_sys or 0) and len(k.get('read_pieces') or [])>=own: new=own*(-1 if new<0 else 1)
            # only RAISE an old decided reading of the same kind
            od=adj['detail'].get('written_fifths') if adj['outcome']!='decided' else old
            if od is not None and ((od<0)!=(new<0) or abs(new)<=abs(od)): new=None
        tag=None
        if new is None: tag='silent'
        elif fv is None: tag='no_final'
        elif new==fv and (old is None or old!=fv): tag='GAIN'
        elif new==fv: tag='same_right'
        elif old is not None and new==old: tag='same_as_old_wrong?'
        else: tag='WRONG'
        res[tag]+=1
        if tag in ('GAIN','WRONG','same_as_old_wrong?','no_final'): rows.append((tag,notes.get(s,0),s,clef,adj['reason'],old,fv,new,info,marks))
        if tag=='GAIN': gain+=notes.get(s,0)
    print(plate,dict(res),'fill notes on GAIN staves',gain)
    for r in sorted(rows,key=lambda r:(r[0],-r[1])): print(r)
run(sys.argv[1])
