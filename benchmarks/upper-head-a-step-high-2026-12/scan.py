"""Every pair of written heads on one stem in the 2.469 OFF arm (Litolff p1-p3), the upper head's box extended down over the
contiguous ink between it and the lower head's box (E4-ink). Which positions change, and are they right by Sean's bar truth."""
import json,re,sys,pickle,collections,numpy as np
sys.path.insert(0,'.')
import finder as F
by,vby,aby=pickle.load(open('idx.pkl','rb'))
S=json.load(open('off.symbols.json'))
LET='CDEFGAB'
G={}
def gray(p):
    if p not in G:
        rgb=np.load('/private/tmp/claude-501/s/939606582134/scratchpad/w/bin/lit%d.npz'%p)['rgb']
        G[p]=(rgb.mean(axis=2) if rgb.ndim==3 else rgb)<128
    return G[p]
TR={}
for p in (2,3):
    d=json.load(open('../w/truth/imslp984073_%d.json'%p))
    for b in d['bars']:
        ev=b['events']
        if not isinstance(ev,str) or 'pitch' not in (b.get('kinds_complete') or []): continue
        ps=set(re.findall(r'([A-G])[#bn]*(\d)',ev))
        TR[(p,b['place']['system'],b['place']['staff'],b['place']['cell'])]=(b['place']['bar'],ps)
def wp(p):
    m=re.match(r'([A-G])(.*)$',p); r=m.group(2); o=int(r[-1]); return m.group(1),o
def shift(l,o,k):  # k steps DOWN
    i=o*7+LET.index(l)-k; return LET[i%7],i//7
hosts=[h for h in S['hosts'] if h['kind']=='note' and h['pitch']]
grp=collections.defaultdict(list)
for h in hosts: grp[(h['page'],h['part'],h['measure'],h['onset'],h['voice'])].append(h)
out=[];cnt=collections.Counter()
for k,hs in grp.items():
    hs.sort(key=lambda h:h['cy'])
    for up,lo in zip(hs,hs[1:]):
        ub,lb=up['box'],lo['box']; w=min(ub[2],lb[2])-max(ub[0],lb[0])
        if w<0.6*min(ub[2]-ub[0],lb[2]-lb[0]): continue
        po=[o for o in by.get(up['rg'],[]) if o['quantity']=='notehead_staff_position']
        if not po: continue
        po=po[-1]; d=po['detail']
        sub=up['rg'].split('/'); 
        sp_rows=[o for o in by.get('cell/%s/%s/%s/%s'%tuple(sub[1:5]),[]) if o['quantity']=='cell_staff_space']
        cnt['pairs']+=1
        if lb[1]<=ub[3]: cnt['abut_or_overlap']+=1; continue
        if 'from_head_hole' in d or 'from_head_cut' in d or 'from_head_ink' in d: cnt['already_moved_by_own_reader']+=1; continue
        p=up['page']; ink=gray(p)
        cx0=int(max(ub[0],lb[0])+0.25*w); cx1=int(min(ub[2],lb[2])-0.25*w)
        rows=[ink[y,cx0:cx1].mean() for y in range(int(ub[3]),int(lb[1])+1)]
        if not rows or min(rows)<0.25: cnt['white_between']+=1; continue
        hsx=(ub[3]-ub[1]+lb[3]-lb[1])  # unused
        # half step in page px from the two boxes' positions is unknown; take from the low head's position row vs page grid:
        lpo=[o for o in by.get(lo['rg'],[]) if o['quantity']=='notehead_staff_position'][-1]
        detu=d.get('detector_position_float',po['value']); detl=lpo['detail'].get('detector_position_float',lpo['value'])
        uc=(ub[1]+ub[3])/2; lc=(lb[1]+lb[3])/2
        hs_page=(lc-uc)/(detl-detu) if detl!=detu else None
        if not hs_page or hs_page<=0: continue
        newc=(ub[1]+lb[1])/2; newpos=detu+(newc-uc)/hs_page
        old=int(round(po['value'])); new=int(round(newpos))
        cnt['extended']+=1
        if new==old: cnt['same_step']+=1; continue
        cnt['moved']+=1
        l,o=wp(up['pitch']); nl,no=shift(l,o,new-old)
        sysi,st,cell=int(sub[2]),int(sub[3]),int(sub[4])
        t=TR.get((p,sysi,st,cell)); verdict='no_truth'
        if t:
            a=(l,str(o)) in t[1]; b=(nl,str(no)) in t[1]
            verdict={(False,True):'FIXED',(True,False):'BROKEN',(True,True):'both_in_bar',(False,False):'neither'}[(a,b)]
        cnt[verdict]+=1
        out.append((verdict,p,up['part'],up['measure'],up['rg'],lo['pitch'],up['pitch'],'->',nl+str(no),round(po['value'],2),round(newpos,2),up['type']))
for x in sorted(out): print(*x,sep='\t')
print(dict(cnt))
