import sys,json,pickle
sys.path.insert(0,'.')
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
from tools.omr.staged.lane_report import traced_export
plate=sys.argv[1]; S='/private/tmp/claude-501/s/939606582134/scratchpad/r2513/'
r=load_record(S+plate+'/work/%s.on.gathered.record.json'%plate)
if 'record' not in r: r={'record':r,'summary':{}}
with traced_export():
    xml,rep=E.to_musicxml(r)
keys=[k for k in rep if any(s in k for s in('fermata','ornament','wedge','artic','dot_role','balance'))]
for k in keys: print(k, json.dumps(rep[k],default=str)[:600])
pickle.dump((r['record']['observations'],r['record']['verdicts']),open(S+plate+'_obsver.pkl','wb'))
