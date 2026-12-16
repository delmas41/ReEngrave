"""glyph -> Sean's truth value (quarters) on his three pages, matched by place (page/system/staff/cell) and pitch letter+octave;
where one pitch appears with several lengths in the bar, by left-to-right order of the glyph boxes against the onsets."""
import json, collections, pickle, sys, re
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abf34729547cde430')
from tools.omr.staged import bar_truth as B
from lib import D, S, one
PAGES = {'litolff': (S + '/2564/lit', (2, 3)), 'brahms': (S + '/bf', (1,))}
out = {}
for plate, (d, pages) in PAGES.items():
    T = B.load_truth(plate)
    xs = {}
    for p in pages:
        for line in open('%s/slices/p%d.observations.jsonl' % (d, p)):
            if '"glyph_box"' not in line: continue
            o = json.loads(line)
            if o.get('quantity') != 'glyph_box': continue
            bb = (o.get('detail') or {}).get('bbox_page_px')
            if bb: xs[o['subject']] = float(bb[0])
    G = D[plate]['G']
    m = {}
    stats = collections.Counter()
    for p in pages:
        bars = T[(plate, p)]
        for bar in bars:
            pl = bar['place']; cell = '%d/%d/%d/%d' % (p, pl['system'], pl['staff'], pl['cell'])
            try:
                voices = B.parse_bar(bar['events'])
            except Exception:
                stats['bad_bar'] += 1; continue
            by_pitch = collections.defaultdict(list)   # 'C3' -> [(onset, dur_q, dots, type)]
            for v in voices:
                for t, e in zip(B.onsets(v), v):
                    for pp in e['pitches']:
                        by_pitch['%s%d' % (pp['step'], pp['octave'])].append((t, e['dur_q'], e['dots'], e['type']))
            # glyphs of this cell with a pitch
            gl = collections.defaultdict(list)
            for g, qs in G.items():
                if '/'.join(g.split('/')[1:5]) != cell: continue
                pv = one([r for r in qs.get('pitch', []) if r['outcome'] == 'decided'])
                if not pv or not isinstance(pv['value'], str): continue
                mm = re.fullmatch(r'([A-G])[#bxn]*(\d)', pv['value'].replace('bb', 'b'))
                if not mm: continue
                gl[mm.group(1) + mm.group(2)].append(g)
            for pk, gs in gl.items():
                tv = by_pitch.get(pk)
                if not tv:
                    for g in gs: m[g] = None
                    stats['pitch_not_in_truth'] += len(gs); continue
                vals = {x[1] for x in tv}
                if len(vals) == 1:
                    for g in gs: m[g] = (tv[0][1], tv[0][2], tv[0][3], 'unique'); stats['unique'] += 1
                else:
                    gs2 = sorted(gs, key=lambda g: xs.get(g, 0))
                    tv2 = sorted(tv)
                    if len(gs2) == len(tv2):
                        for g, x in zip(gs2, tv2): m[g] = (x[1], x[2], x[3], 'order'); stats['order'] += 1
                    else:
                        for g in gs: m[g] = ('ambiguous', sorted(vals)); stats['ambiguous'] += len(gs)
    out[plate] = m
    print(plate, len(m), dict(stats))
pickle.dump(out, open(S + '/l2568/work/truth.pkl', 'wb'))
