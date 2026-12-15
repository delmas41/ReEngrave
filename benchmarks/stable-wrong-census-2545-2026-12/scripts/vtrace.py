"""Re-export a 2.535 BASE record with _voice_split / _measure_xml logged for target cells (no product change). python3 vtrace.py plate cell,cell..."""
import sys, json, collections
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af1b59c68677641cc')
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
W='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a421747247311f11b/out/2535/w/'
plate=sys.argv[1]; targets=set(tuple(map(int,c.split('/'))) for c in sys.argv[2].split(','))
LOG=collections.defaultdict(list)
def cellkey(run,i):
    c=run.cells.get(i)
    if c is None: return None
    for d in c.detections:
        s=d.get('glyph') or d.get('subject') or ''
        if isinstance(s,str) and s.startswith('glyph/'):
            return tuple(map(int,s.split('/')[1:5]))
    return None
ovs=E._voice_split
def vs(rec,run,i,events,why=None):
    w=[] if why is None else why
    r=ovs(rec,run,i,events,w)
    k=cellkey(run,i)
    if k in targets:
        LOG[k].append(('voice_split', None if r is None else [len(s) for s in r], list(w)))
    return r
E._voice_split=vs
opv=E._place_voices_in_time
def pv(streams,judged,divisions,unplaced,counters,family=None):
    before=dict(counters)
    r=opv(streams,judged,divisions,unplaced,counters,family=family)
    new={k:v-before.get(k,0) for k,v in counters.items() if v!=before.get(k,0)}
    # cell unknown here; record anyway when streams hold target glyphs
    ks=set()
    for s in streams:
        for e in s:
            for h in (e.get('noteheads') or [])+[e]:
                g=h.get('glyph')
                if isinstance(g,str) and g.startswith('glyph/'): ks.add(tuple(map(int,g.split('/')[1:5])))
    for k in ks & targets:
        LOG[k].append(('place_in_time', r is not None, new))
    return r
E._place_voices_in_time=pv
res=load_record(W+plate+'.base1.gathered.record.json')
xml,report=E.to_musicxml(res)
for k in sorted(LOG):
    print(k)
    seen=set()
    for x in LOG[k]:
        s=json.dumps(x,default=str)
        if s in seen: continue
        seen.add(s); print('   ',s[:300])
