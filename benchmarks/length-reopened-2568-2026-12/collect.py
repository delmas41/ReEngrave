"""2.568 step 1: per notehead glyph, every verdict on its length and the facts under it, from 2.564's per-page row files of the
20261216-night records (read-only; one pass over each page file), plus the REAL export's fate per glyph (2.564's exp/sN.json)."""
import collections, glob, json, os, pickle, sys
S = '/private/tmp/claude-501/s/939606582134/scratchpad'
PLATES = {'litolff': S + '/2564/lit', 'brahms': S + '/bf'}
QV = {'duration', 'head_stem', 'stem_direction', 'stem_value', 'pitch', 'notehead_is_not_a_notehead', 'unison_voices', 'event'}
out = {}
for plate, d in PLATES.items():
    G = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in sorted(glob.glob(d + '/slices/p*.verdicts.jsonl')):
        for line in open(f):
            if '"glyph/' not in line[:120]:
                continue
            o = json.loads(line)
            q = o.get('quantity')
            if q not in QV:
                continue
            s = o.get('subject') or ''
            if not s.startswith('glyph/'):
                continue
            for k in ('declined', 'excluded', 'missing', 'basis', 'basis_from'):
                o.pop(k, None)
            G[s][q].append(o)
    fates, colors, red = {}, {}, {}
    for f in glob.glob(d + '/exp/s*.json'):
        j = json.load(open(f))
        fates.update(j['fates'])
        for k, v in j['notes'].items():
            colors[k] = v
        red.update(j.get('red_bar_glyphs') or {})
    out[plate] = {'G': {k: dict(v) for k, v in G.items()}, 'fates': fates, 'notes': colors, 'red': red}
    print(plate, len(G), len(fates), len(colors), flush=True)
pickle.dump(out, open(S + '/l2568/work/collect.pkl', 'wb'), protocol=pickle.HIGHEST_PROTOCOL)
