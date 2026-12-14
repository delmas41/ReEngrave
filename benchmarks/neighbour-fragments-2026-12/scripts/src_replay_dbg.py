import sys,os,json,pathlib,time,pickle
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR
CELLS={(0,4),(1,1),(2,2),(2,5),(3,3),(3,4),(3,5),(5,0),(6,0),(8,0),(10,4)}
diag=[]
o_vs=E._voice_split
def vs(rec,run,cell_index,events,why=None):
    w=[] if why is None else why
    r=o_vs(rec,run,cell_index,events,w)
    if run.page==1 and run.system==0 and (run.staff,cell_index) in CELLS:
        diag.append(dict(staff=run.staff,cell=cell_index,why=list(w),split=None if r is None else [[ (e.get('kind'),[h.get('glyph','').split('/')[-1] for h in e.get('noteheads') or []] or (e.get('rest') or {}).get('glyph','').split('/')[-1]) for e in s] for s in r],
          events=[(e.get('kind'),[h.get('glyph','').split('/')[-1] for h in e.get('noteheads') or []] or (e.get('rest') or {}).get('glyph','').split('/')[-1], round(float(e.get('x_position') or 0))) for e in events]))
    if why is not None: why[:]=w
    return r
E._voice_split=vs
D=pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night/brahms-keyed/9b7f9b7e5316')
rec=LR.load_slices(D); rec['verdicts']=[]
log,_=RR.rebuild_gather(rec); RR.run_stages(log)
result={'record':log.to_json(),'summary':log.summary()}
with LR.traced_export():
    xml,report=E.to_musicxml(result)
json.dump(diag,open(sys.argv[1],'w'),default=str,indent=0)
print(len(diag))
