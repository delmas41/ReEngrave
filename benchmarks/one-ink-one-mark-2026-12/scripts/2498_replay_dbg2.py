import sys,os,json,pathlib
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR
diag=[]
o=E._place_items_in_time
def pit(items,judged,divisions,unplaced,counters,family=None):
    before=dict(counters)
    r=o(items,judged,divisions,unplaced,counters,family=family)
    if unplaced:
        diag.append(dict(unplaced=[(u['sub'],u['reason']) for u in unplaced],placed=r is not None,notes=[ [h.get('glyph') for h in e.get('noteheads') or []] or (e.get('rest') or {}).get('glyph') for e,_ in items]))
    return r
E._place_items_in_time=pit
D=pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night/brahms-keyed/9b7f9b7e5316')
rec=LR.load_slices(D); rec['verdicts']=[]
log,_=RR.rebuild_gather(rec); RR.run_stages(log)
result={'record':log.to_json(),'summary':log.summary()}
with LR.traced_export():
    xml,report=E.to_musicxml(result)
json.dump(diag,open(sys.argv[1],'w'),default=str,indent=0)
print(len(diag))
