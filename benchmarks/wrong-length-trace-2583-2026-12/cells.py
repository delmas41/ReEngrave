"""2.583 trace: per problem cell, the bar-truth items (length wrong / unwritten) and every head/rest box in the cell with the
duration verdict, the stem reach, and whether the stem tip lies outside the cell crop. Saved files only (no re-adjudication).
usage: python3 cells.py PLATE ARM   (brahms two | litolff off)  -> writes cells_<plate>.json"""
import json, sys, re, collections, pathlib
SC = pathlib.Path('/private/tmp/claude-501/s/939606582134/scratchpad')
W = SC / 'l2583'
plate, arm = sys.argv[1], sys.argv[2]
G = SC / ('read3/on/%s.on.gathered.record.json' % plate)
M = SC / ('l2568r2/out/%s.%s.mini-record.json' % (plate, arm))
X = SC / ('l2568r2/out/%s.%s.musicxml' % (plate, arm))
rec = json.load(open(G))['record']; mini = json.load(open(M))
files = [W / ('bt_brahms_%s.json' % arm)] if plate == 'brahms' else [W / ('bt_litolff_%s_p2.json' % arm), W / ('bt_litolff_%s_p3.json' % arm)]
items = []
for f in files: items += json.load(open(f))['items']
bad = [i for i in items if i['kind'] in ('value', 'rest') and i['verdict'] != 'right']
cellkey = lambda i: (i['page'], i['system'], i['staff'], i['cell'])
byc = collections.defaultdict(list)
for i in bad: byc[cellkey(i)].append(i)
# every pitch item of the cell (right ones too) for the 'other side'
allc = collections.defaultdict(list)
for i in items: allc[cellkey(i)].append(i)
obs = collections.defaultdict(list)
for x in rec['observations']: obs[x['subject']].append(x)
ver = collections.defaultdict(list)
for v in mini['verdicts']: ver[v['subject']].append(v)
written = set(re.findall(r'rg="(glyph/[^"]+)"', open(X).read()))
out = {}
def q(s, name):
    return [x for x in obs.get(s, []) if x['quantity'] == name]
for ck in sorted(byc):
    cs = 'cell/%d/%d/%d/%d' % ck
    cb = q(cs, 'cell_box'); cb = cb[0]['value'] if cb else None
    heads = []
    for k in obs:
        if not k.startswith('glyph/%d/%d/%d/%d/' % ck): continue
        n = int(k.split('/')[-1])
        if n >= 100000: continue
        gb = q(k, 'glyph_box')
        if not gb: continue
        cls = gb[0]['value'][0]
        if not (cls.startswith('notehead') or cls.startswith('rest') or cls.startswith('flag')): continue
        bb = gb[0]['detail']['bbox_page_px']
        r = dict(g=k, n=n, cls=cls, x=round((bb[0]+bb[2])/2), y=round((bb[1]+bb[3])/2), box=[round(v) for v in bb], conf=round(gb[0].get('score') or 0, 2) if False else None)
        hs = q(k, 'head_stem_reach')
        if hs:
            d = hs[0]['detail']; r['stem'] = hs[0]['value']; r['up_tip'] = d.get('up_tip_y'); r['down_tip'] = d.get('down_tip_y'); r['up_ext'] = d.get('up_ext'); r['down_ext'] = d.get('down_ext')
            if cb:
                if hs[0]['value'] == 'up' and d.get('up_tip_y') is not None: r['tip_outside'] = d['up_tip_y'] < cb[1]
                if hs[0]['value'] == 'down' and d.get('down_tip_y') is not None: r['tip_outside'] = d['down_tip_y'] > cb[3]
        dv = [v for v in ver.get(k, []) if v['quantity'] == 'duration']
        if dv: r['dur'] = [dv[-1]['outcome'], dv[-1]['reason'], dv[-1]['value'] if dv[-1]['outcome'] == 'decided' else None]
        nv = [v for v in ver.get(k, []) if v['quantity'] == 'notehead_is_not_a_notehead']
        if nv: r['refuse'] = [nv[-1]['outcome'], nv[-1]['reason'], nv[-1]['value']]
        r['written'] = k in written
        heads.append(r)
    heads.sort(key=lambda r: r['x'])
    out['/'.join(map(str, ck))] = dict(cell=ck, cell_box=cb, items=[{k: i[k] for k in ('kind', 'verdict', 'flag', 'where', 'sub', 'truth', 'got', 'bar_marks')} for i in byc[ck]], heads=heads)
json.dump(out, open(W / ('cells_%s.json' % plate), 'w'), default=str)
print(plate, len(out), 'cells')
