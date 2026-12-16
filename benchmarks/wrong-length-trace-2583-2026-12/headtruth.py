"""2.583: match each WRITTEN note of an arm's file (rg stamp -> head box) to Sean's bar-truth value item at its place
(cell, beat, pitch), so a condition on the ink can be counted on notes written RIGHT as well as wrong. Saved files only.
usage: python3 headtruth.py PLATE ARM -> headtruth_<plate>.json  {glyph: {cell, beat, pitch, got, truth, verdict}}"""
import sys, json, re, pathlib, collections
import xml.etree.ElementTree as ET
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab4cd47631c12768e')
from tools.omr.staged import bar_truth as BT
SC = pathlib.Path('/private/tmp/claude-501/s/939606582134/scratchpad'); W = SC / 'l2583'
plate, arm = sys.argv[1], sys.argv[2]
X = SC / ('l2568r2/out/%s.%s.musicxml' % (plate, arm))
files = [W / ('bt_brahms_%s.json' % arm)] if plate == 'brahms' else [W / ('bt_litolff_%s_p2.json' % arm), W / ('bt_litolff_%s_p3.json' % arm)]
items = []
for f in files: items += json.load(open(f))['items']
vidx = {}
for i in items:
    if i['kind'] == 'value': vidx[(i['page'], i['system'], i['staff'], i['cell'], i['sub'])] = i
root = ET.parse(X).getroot()
out = {}
for part in root.findall('part'):
    div = None
    for m in part.findall('measure'):
        d_ = m.find('attributes/divisions')
        if d_ is not None: div = float(d_.text)
        t = {}; last = {}
        for el in m:
            if el.tag == 'forward':
                v = el.findtext('voice') or '1'; t[v] = t.get(v, 0) + float(el.findtext('duration') or 0) / (div or 1); continue
            if el.tag != 'note': continue
            v = el.findtext('voice') or '1'
            if el.find('chord') is not None: on = last.get(v, t.get(v, 0))
            else:
                on = t.get(v, 0); last[v] = on
                dq = BT._type_q(el.findtext('type') or '', len(el.findall('dot'))) if el.findtext('type') else (float(el.findtext('duration') or 0) / (div or 1))
                if el.find('rest') is not None and el.find('rest').get('measure') == 'yes': dq = float(el.findtext('duration') or 0) / (div or 1)
                t[v] = on + (dq or 0)
            rg = el.get('rg'); p = el.find('pitch')
            if not rg or p is None or el.get('print-object') == 'no': continue
            c = BT.cell_of_rg(rg)
            if not c: continue
            pit = BT.pname(p.findtext('step'), int(p.findtext('octave')), int(float(p.findtext('alter') or 0)))
            key = c + ('beat %g %s' % (round(on, 4), pit),)
            it = vidx.get(key)
            out[rg] = dict(cell=list(c), beat=round(on, 4), pitch=pit, got=el.findtext('type'), dots=len(el.findall('dot')), verdict=it['verdict'] if it else None,
                           truth=it['truth'] if it else None, gotv=it['got'] if it else None)
json.dump(out, open(W / ('headtruth_%s.json' % plate), 'w'))
c = collections.Counter(v['verdict'] for v in out.values())
print(plate, len(out), 'written pitched notes with an rg; value verdict:', dict(c))
