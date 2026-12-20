import sys,json
sys.path.insert(0,'.')
from tools.omr.staged.record_io import load_record
R=load_record(sys.argv[1])['record']
want={f"staff/4/0/{i}" for i in sys.argv[2].split(',')} if len(sys.argv)>2 else None
for v in R['verdicts']:
    if v['quantity']=='clef' and v['subject'] in want:
        print(v['subject'],v['outcome'],v['value'],v['decider'],v['reason'])
for o in R['observations']:
    d=o.get('detail') or {}
    if o['quantity']=='claimed_area' and d.get('owner')=='clef' and o['subject'] in want:
        print('  claim',o['subject'],d.get('cell'),d.get('change'),d.get('kind'),d.get('source'),o['value'])
