exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/r2602/h_moz.py').read())
import pickle, time, dataclasses
from tools.omr.staged import hairpin_reach as HR, claims as CL
from tools.omr import direction_lexicon as DL
P='/private/tmp/claude-501/s/939606582134/scratchpad/r2602/'
WORK={'litolff':'beethoven--symphony-5-op67','brahms':'brahms--symphony-1-op68'}
LABELS=['Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet','Timpani','Violin','Viola','Cello','Contrabass']
jobs=[('litolff',[11,16],B+'litolff/'),('brahms',[0,5,8,12,14,19,25],B+'brahms/')]
class Spy:
    def __init__(s,name,fn,log):
        s.name,s.fn,s.log=name,fn,log
        if hasattr(fn,'tight'): s.tight=Spy2(name+'-tight-fn',fn.tight,log)
    def __call__(s,crops):
        out=list(s.fn(crops)); s.log.append((s.name,'wide',[c.shape for c in crops],out)); return out
class Spy2:
    def __init__(s,name,fn,log): s.name,s.fn,s.log=name,fn,log
    def __call__(s,crops):
        out=list(s.fn(crops)); s.log.append((s.name,'tight',[c.shape for c in crops],out)); return out
from tools.omr.staff_labels_surya import worker_session
res={}
t0=time.time()
WS=worker_session(); WS.__enter__()
for plate,pages,base in jobs:
    rec=pathlib.Path(base+f'{plate}.off.mini-record.json')
    obs={p:[] for p in pages}
    for o in iter_array(rec,'observations'):
        p=int(o['subject'].split('/')[1])
        if p in obs: obs[p].append(o)
    for p in pages:
        pws,cells,local=load(plate,p)
        pd,n=page_dict_for(pws,cells,local,obs[p])
        if HR.enabled(): pd['erase_through_lines']=True
        ink={}
        cands=DT.find_candidates(pws,pd,refine_boxes=True,_ink_out=ink)
        readers=DT.default_readers(pws.page)
        log=[]
        spied=[(nm,Spy(nm,fn,log)) for nm,fn in readers]
        scope=DL.scope_for(WORK[plate],LABELS,tempo_marks=CL.words_first_enabled())
        found,info=DT.read_directions(pws,pd,readers=spied,scan_order=True,lexicon_scope=scope,candidates=cands,ink=ink)
        cs=list(info.get('candidates') or cands)
        seen=info.get('seen',{})
        acc={d.candidate_index:d for d in found}
        rows=[]
        for i,c in enumerate(cs):
            d=acc.get(i)
            rows.append(dict(i=i,staff=c.staff_index,meas=c.measure_index,bbox=[int(v) for v in c.bbox_page],placement=c.placement,ncomp=c.n_components,
                 accepted=(d.text if d else None),cat=(d.category if d else None),reader=(d.reader if d else None),seen=list(seen.get(i,[])) if not d else None,sibling=i>=len(cands)))
        res[(plate,p)]=dict(rows=rows,readers=[n for n,_ in readers],ndet=n,ncand=len(cands),local={str(k):v for k,v in local.items()},info={k:v for k,v in info.items() if k in('n_read','n_accepted','n_lettered','n_sibling_windows','n_sibling_read','n_line_retry','rejected')})
        print(plate,p,'dets',n,'cands',len(cands),'total',len(cs),'acc',len(found),'readers',[n for n,_ in readers],round(time.time()-t0),flush=True)
        pickle.dump(res,open(P+'run_nt.pkl','wb'))
        del pws,cells
