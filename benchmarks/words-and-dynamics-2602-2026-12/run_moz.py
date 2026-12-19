exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/r2602/h_moz.py').read())
import pickle, time
from tools.omr.staged import hairpin_reach as HR, claims as CL
from tools.omr import direction_lexicon as DL
P='/private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/'
REC='/private/tmp/claude-501/s/939606582134/scratchpad/r3/moz/mozart.off.mini-record.json'
LABELS=['Flauto','Oboi','Fagotti','Corni','Violino','Viola','Violoncello','Basso']
from tools.omr.staff_labels_surya import worker_session
res={}; t0=time.time()
WS=worker_session(); WS.__enter__()
pages=[0,6,7]
obs={p:[] for p in pages}
for o in iter_array(pathlib.Path(REC),'observations'):
    p=int(o['subject'].split('/')[1])
    if p in obs: obs[p].append(o)
for p in pages:
    pws,cells,local=load('mozart',p)
    pd,n=page_dict_for(pws,cells,local,obs[p])
    if HR.enabled(): pd['erase_through_lines']=True
    ink={}
    cands=DT.find_candidates(pws,pd,refine_boxes=True,_ink_out=ink)
    readers=DT.default_readers(pws.page)
    scope=DL.scope_for('mozart--symphony-40-in-g-minor-k550',LABELS,tempo_marks=CL.words_first_enabled())
    found,info=DT.read_directions(pws,pd,readers=readers,scan_order=True,lexicon_scope=scope,candidates=cands,ink=ink)
    cs=list(info.get('candidates') or cands); seen=info.get('seen',{}); acc={d.candidate_index:d for d in found}
    rows=[]
    for i,c in enumerate(cs):
        d=acc.get(i)
        rows.append(dict(i=i,staff=c.staff_index,meas=c.measure_index,bbox=[int(v) for v in c.bbox_page],placement=c.placement,
             accepted=(d.text if d else None),cat=(d.category if d else None),seen=list(seen.get(i,[])) if not d else None,sibling=i>=len(cands)))
    res[('mozart',p)]=dict(rows=rows,local={str(k):v for k,v in local.items()},scope=scope.to_json())
    print('mozart',p,'dets',n,'cands',len(cands),'total',len(cs),'acc',len(found),round(time.time()-t0),flush=True)
    pickle.dump(res,open(P+'run_moz.pkl','wb'))
WS.__exit__(None,None,None)
