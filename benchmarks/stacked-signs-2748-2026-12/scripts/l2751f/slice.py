"""usage: slice.py NIGHT OUT PAGES -- the gather rows of some pages (and of no page) of a whole-movement record, streamed"""
import sys,os,json,pathlib
sys.path.insert(0,os.getcwd())
from tools.omr.staged import record_io as R
from tools.omr.staged.claim_order_replay import page_of
from tools.omr.staged.record import READERS,Q
pages={int(p) for p in sys.argv[3].split(',')}
d=R.load_record(sys.argv[1]); rec=d['record']; rec['verdicts']=[]; okr,okq=READERS.all(),Q.all()
for k in('observations','abstentions'):
    rec[k]=[o for o in rec[k] if (page_of(o) is None or page_of(o) in pages) and o.get('reader') in okr and o.get('quantity') in okq]; print(k,len(rec[k]))
out={k:v for k,v in d.items() if k in('record','provenance','weight_routing')}; out['stopped_after']='gather'
print(json.dumps(d['provenance'].get('settings',{}).get('args'))[:600], d['provenance'].get('commit'))
open(sys.argv[2],'w').write(R.dumps_for_file(out))
