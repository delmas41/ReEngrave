"""usage: strip.py IN OUT -- the gather half of a saved five-stage record (verdicts dropped, marked stopped after gather)"""
import json,sys,os
sys.path.insert(0,os.getcwd())
from tools.omr.staged import record_io as R
from tools.omr.staged.record import READERS,Q
d=R.load_record(sys.argv[1]); rec=d['record']; print(list(rec), {k:len(v) for k,v in rec.items() if isinstance(v,list)})
rec['verdicts']=[]
okr,okq=READERS.all(),Q.all()
for k in('observations','abstentions'):
    n=len(rec.get(k,[])); rec[k]=[o for o in rec.get(k,[]) if o.get('reader') in okr and o.get('quantity') in okq]; print(k,n,len(rec[k]))
out={k:v for k,v in d.items() if k in('record','provenance','weight_routing')}; out['stopped_after']='gather'
open(sys.argv[2],'w').write(R.dumps_for_file(out))
