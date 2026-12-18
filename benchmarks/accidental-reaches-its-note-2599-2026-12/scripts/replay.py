"""2.599 (from 2.559's rp2.py): replay the by-ink accidental reader on one saved page with per-stroke tracing; also dumps the page's strokes
(kind, box, joined_to, touches) and the fused-stack groups with their refusal word. usage: replay.py PAGE PLATE SLICE_RECORD OUT"""
import sys, os, json, time, inspect, pickle, textwrap
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE","0")
from tools.omr.staged import lane_report as LR, cell_map as CM, gather as G, page_accidental_ink as PAI, page_strokes as PST, barline_columns as BCOL
from tools.omr.staged import claim_order_replay as COR
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.record import Q, Scope
from tools.omr.staged import record as R
page=int(sys.argv[1]); plate=sys.argv[2]; RECP=sys.argv[3]; OUT=sys.argv[4]
t0=time.time()
rec=json.load(open(RECP))['record']; rec={k:rec.get(k,[]) for k in ('observations','abstentions','verdicts')}
# keep only rows of this page + document rows
def pg(o):
    s=o['subject']; p=s.split('/')
    return (p[0]=='document') or (len(p)>1 and p[1]==str(page))
rec={k:[o for o in v if pg(o)] for k,v in rec.items()}
rec['verdicts']=[]
pdf=LR.LIB/LR.PLATES[plate]['pdf']
[(pws,cells)]=CM.load_prepared(pdf,[page])
local=G._system_local(pws.staves)
det=COR.detections_from_rows(rec,cells,local)
pm=PST.map_page(pws,cells,local,det,BCOL.fit_columns(pws) or None)
print('page map',len(pm.strokes),'strokes',round(time.time()-t0),'s',flush=True)
log,_=RR.rebuild_gather(rec)
sub=R.page(page)
LATER={'head','accidental_ink','stem','beam','flag','rest','dot','articulation'}
class Shim:
    def rows(self,q,s,scope=None):
        return [r for r in log.rows(q,s,scope=scope) if str((r.detail or {}).get('owner') or '') not in LATER]
sh=Shim()
heads,boxed,reads=PAI._detector_reads(cells,local,det)
rects,ids=PAI.earlier_claims(sh,sub)
owners=PAI.earlier_owners(sh,sub)
hdr=PAI.header_claims(sh,sub)
wr=PAI.word_rects(sh,sub)
src=inspect.getsource(PAI.read_page)
src=src.replace("    for i, s in enumerate(strokes):\n","    for i, s in enumerate(strokes):\n        cur[0] = i\n",1)
src=src.replace("    def count(why: str) -> None:\n        reasons[why] = reasons.get(why, 0) + 1\n","    def count(why: str) -> None:\n        reasons[why] = reasons.get(why, 0) + 1\n        TRACE.setdefault(cur[0], []).append(why)\n        if why.startswith('fused_stack') and CURG[0] is not None:\n            GTRACE.setdefault(CURG[0], []).append(why)\n",1)
src=src.replace("    reasons: Dict[str, int] = {}\n","    reasons: Dict[str, int] = {}\n    cur = [None]\n",1)
assert 'cur[0] = i' in src and 'TRACE.setdefault' in src and 'cur = [None]' in src
ns=dict(PAI.__dict__); TRACE={}; ns['TRACE']=TRACE
GTRACE={}; CURG=[None]; GROUPS={}; ns['GTRACE']=GTRACE; ns['CURG']=CURG; ns['GROUPS']=GROUPS
gsrc=inspect.getsource(PAI.sharp_stacks)
gsrc=gsrc.replace("        mem = sorted(grp)\n","        mem = sorted(grp)\n        CURG[0] = tuple(mem)\n        GROUPS[tuple(mem)] = sorted(set(mem) & taken)\n",1)
assert 'CURG[0] = tuple(mem)' in gsrc
exec(gsrc,ns)
exec(src,ns)
found,reasons=ns['read_page'](pm.strokes,float(pm.sp),heads,boxed,rects,reads,ids,hdr,owners,fused=PAI.fused_enabled(),masks=pm.masks,scale=float(pm.scale),
   barlines=pm.barlines,stroke_staff=PAI.stroke_staves(pm,local),letter=PAI.letter_sharp_enabled() and PAI.fused_enabled(),word_rects=wr)
print('found',len(found),{k:v for k,v in reasons.items()},round(time.time()-t0),'s',flush=True)
blocked=set(PAI.real_head_strokes(pm.strokes,heads,boxed,float(pm.sp)))
held=PAI.held_strokes(pm.strokes,rects,boxed,reads)|set(ids)
out=dict(groups=[dict(mem=list(k),taken=v,why=GTRACE.get(k,[])) for k,v in GROUPS.items()],found=found,reasons=reasons,trace={str(k):v for k,v in TRACE.items()},blocked=sorted(blocked),held=sorted(held),
  strokes=[dict(i=i,kind=s.kind,box=list(s.box),len=s.length_sp,sp=s.staff_space_local,touches=[(int(a),float(b)) for a,b in (s.touches or [])],joined=[(int(a),h) for a,h in (s.joined_to or [])]) for i,s in enumerate(pm.strokes)],
  owners={str(k):v for k,v in owners.items()},heads=[(h.box,h.conf) for h in heads],boxed=boxed,reads=reads)
json.dump(out,open(OUT,'w'))
print('done',round(time.time()-t0),'s')
