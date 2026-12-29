"""the control: today's word reader (tools/omr/direction_text.py, unchanged) on one page of a new score. It needs the note reader's boxes first, so those are read here.
NOT done here: the hairpin erase (it needs the whole hairpin step). usage: r3today.py PL P"""
import sys,os,time,pickle,types,collections,resource
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE']='0'
from r3prep import PDF,L
from tools.omr.staged import gather as G
from tools.omr.staged.record import Log
from tools.omr.staged.pipeline import prepare_pages
from tools.omr.staged import weight_routing as WR
from tools.omr import direction_text as DT
pl,p=sys.argv[1],int(sys.argv[2]); o=f'{L}/r3/today.{pl}.p{p}.pkl'; t0=time.time()
if os.path.exists(o): sys.exit()
(pws,cells),=list(prepare_pages(PDF[pl],[p],dpi=600)); local=G._system_local(pws.staves)
b=f'{L}/r3/boxes.{pl}.p{p}.pkl'
if os.path.exists(b): D=pickle.load(open(b,'rb'))
else:
    from tools.omr.yolo_detector import YoloDetector
    w,_,_=WR.resolve_staged_weights(PDF[pl],[p],weights='auto',route_weights=True,no_weight_routing=False); print('weights',w,flush=True); log=Log()
    det=G.gather_detections(log,cells,local,detector=YoloDetector(w))
    D={k:[(x.smufl_name,x.x_canonical,x.y_canonical,x.width_canonical,x.height_canonical,float(x.confidence),x.category) for x in v] for k,v in det.items()}; pickle.dump(D,open(b,'wb')); print('boxes',sum(map(len,D.values())),round(time.time()-t0),flush=True)
dets={k:[types.SimpleNamespace(smufl_name=x[0],x_canonical=x[1],y_canonical=x[2],width_canonical=x[3],height_canonical=x[4],confidence=x[5],category=x[6]) for x in v] for k,v in D.items()}
pd=G._direction_page_dict(pws,cells,local,dets); pd['erase_ink']=[]; pd['erase_through_lines']=True
scope=G._direction_lexicon_scope(Log(),None,{'dvo':'dvorak--symphonic-variations','sai':'saint-saens--symphony-2'}[pl])
ink={}; cands=DT.find_candidates(pws,pd,refine_boxes=True,_ink_out=ink); t1=time.time()
from tools.omr.staff_labels_surya import worker_session
with worker_session() as ws: found,info=DT.read_directions(pws,pd,readers=DT.default_readers(pws.page),scan_order=True,lexicon_scope=scope,candidates=cands,ink=ink)
allc=info['candidates']
got=[dict(b=list(map(int,allc[q.candidate_index].bbox_page)),t=q.text,reader=q.reader,staff=q.staff_index,cell=q.measure_index) for q in found]
pickle.dump(dict(found=got,cands=[(list(map(int,c.bbox_page)),c.staff_index,c.measure_index) for c in allc],sec=time.time()-t1),open(o,'wb'))
print('TODAY',pl,p,'cands',len(allc),'found',len(got),'ocr',round(time.time()-t1),'total',round(time.time()-t0),'peak MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>>20,[g['t'] for g in got][:40])
