import json
from tools.omr.staged import bar_truth as BT
BT.PLATE_OF_EDITION['imslp575951']='litolff-fullsize'
R=json.load(open('/private/tmp/claude-501/s/856574397030/scratchpad/probeEE_rows.json'))
seen=set()
for r in R:
  if r['cls'] not in ('lost-dot-only','dot lost+other value','dotted, other value','invented dot only','invented dot+other value'): continue
  k=(r['plate'],r['page'],r['system'],r['staff'],r['cell'])
  if k in seen: continue
  seen.add(k)
  for b in BT.load_truth(r['plate'])[(r['plate'],r['page'])]:
    pl=b.get('place',b)
    if (pl.get('system'),pl.get('staff'),pl.get('cell'))==k[2:]: print(k[0][:3],k[1:],r['where'],'|',b['events'],'|',b.get('marks'))
