import sys; sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a575f3812c5637000")
from tools.omr import direction_lexicon as DL
SC = DL.scope_for("beethoven--symphony-5-op67", ["Flute"], tempo_marks=True)
"""2.602 r1 way (c): if every text line the page-wide text pass finds (Probe W's run1 candidates, read or refused) claimed its ink before the dynamic
reader, which dynamic letters would it take? Share of a letter box inside a candidate's box >= 0.5. Right dynamics = what it would wrongly swallow."""
import json, pickle, collections
d = json.load(open('joined.json'))
W = pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/probe-W/run1.pkl', 'rb'))
def inside(b, c):
    ix = max(0, min(b[2], c[2]) - max(b[0], c[0])); iy = max(0, min(b[3], c[3]) - max(b[1], c[1]))
    a = max(1, (b[2] - b[0]) * (b[3] - b[1])); return ix * iy / a
C = collections.Counter(); ex = collections.defaultdict(list)
for i in d:
    if i['kind'] != 'mark:dynamic': continue
    cands = W[(i['plate'], i['page'])]['rows']
    if i['verdict'] == 'right':
        boxes = [(v.get('detail') or {}).get('bbox_page_px') for v in i['lean']['dynamic_letter']]
        grp = 'his dynamic, written right'
    elif i['sub'].startswith('extra') or 'unnamed' in i['sub']:
        boxes = [b['bbox'] for b in i['det_dynamic']]; grp = 'ours where he has none'
    else:
        boxes = [b['bbox'] for b in i['det_dynamic']]; grp = 'his dynamic, lost or wrong'
    boxes = [b for b in boxes if b]
    if not boxes: C[(i['plate'], grp, 'no box')] += 1; continue
    hit = [c for c in cands for b in boxes if inside(b, c['bbox']) >= 0.5]
    acc = [c for c in hit if c["accepted"] and not ((DL.lookup(c["accepted"]) or DL.lookup(c["accepted"], scope=SC)) and (DL.lookup(c["accepted"]) or DL.lookup(c["accepted"], scope=SC)).dynamics)]
    k = 'in a READ line' if acc else ('in a refused line' if hit else 'in no line')
    C[(i['plate'], grp, k)] += 1
    if hit and grp != 'ours where he has none': ex[(i['plate'], grp, k)].append((i['page'], i['where'], i['truth'], [c['accepted'] or (c['seen'] or [''])[0] for c in hit][:2]))
for k, v in sorted(C.items()): print(k, v)
for k, v in ex.items():
    print(k); [print('   ', x) for x in v[:12]]
