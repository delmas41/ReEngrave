"""2.594 trace helper: load a readj record, export it with probes, print what happened to the fermatas / words / dynamics / arcs asked for."""
import json, os, sys, pathlib, collections, pickle
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af"
sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lane_report as L
rp = sys.argv[1]
res = load_record(rp)
if "record" not in res: res = {"record": res, "summary": {}}
PROBE = {}
_pf = E._place_fermatas
def pf(rec, runs):
    PROBE["rec"] = rec; PROBE["runs"] = runs
    return _pf(rec, runs)
E._place_fermatas = pf
with L.traced_export():
    xml, report = E.to_musicxml(res)
rec = PROBE["rec"]; runs = PROBE["runs"]
import code
ns = dict(rec=rec, runs=runs, report=report, xml=xml, E=E, res=res)
exec(open(sys.argv[2]).read(), ns)
