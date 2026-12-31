"""replay.py TREE INPUT OUTPREFIX [--pages 19] -- re-decide a saved gather on TREE; OMR_ switches from the caller's env; pickles the log, writes MusicXML/LY"""
import sys, os, json, gzip, pathlib, time, pickle
tree, inp, out = sys.argv[1:4]
os.environ['OMR_SURYA_KEEP_ALIVE']='0'
sys.path.insert(0,tree); os.chdir(tree)
from tools.omr.staged import export as E, lilypond as LY, record_io as R
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.record import Q, READERS
assert E.__file__.startswith(tree)
print('switches', {k:v for k,v in os.environ.items() if k.startswith('OMR_')})
t0=time.time()
b=pathlib.Path(inp).read_bytes()
if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
d=json.loads(b); del b
if 'record' not in d: d={'record':d}
doc=R.expand_result(d); del d
rec=doc['record']; rec['verdicts']=[]
okr,okq=READERS.all(),Q.all()
for k in ('observations','abstentions'): rec[k]=[o for o in rec.get(k,[]) if o.get('reader') in okr and o.get('quantity') in okq]
log,_=RR.rebuild_gather(rec); del rec, doc
RR.run_stages(log)
pickle.dump(log, open(out+'.pkl','wb'), protocol=4)
if os.environ.get('PKL_ONLY'): print('done',out,round(time.time()-t0),'s'); sys.exit(0)
js={'record':log.to_json(),'summary':log.summary()}; del log
s=R.dumps_for_file(js); del js
def fresh(): return R.expand_result(json.loads(s))
xml,rep=E.to_musicxml(fresh())
pathlib.Path(out+'.musicxml').write_text(xml)
from tools.omr.staged import lane_report as LR
with LR.traced_export():      # stamps every note with its glyph key, so bar_truth can find his bars
    traced,_=E.to_musicxml(fresh())
pathlib.Path(out+'.traced.musicxml').write_text(traced)
r=LY.to_lilypond(fresh())
pathlib.Path(out+'.ly').write_text(r[0] if isinstance(r,tuple) else r)
print('done',out,round(time.time()-t0),'s',flush=True)
