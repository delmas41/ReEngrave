"""2.577 trace (no repo change): per head on one page of a saved page record, what GATHER/ADJUDICATE/EVALUATE hold:
pitch, final accidental verdict (value/decider/reason), the staff key, the barline claim to its left, the nearest
accidental boxes, and Sean's bar-truth join.  usage: extract.py RECORD.json PAGE BARTRUTH.json OUT.json"""
import json, sys, re, collections
rec_path, page, bt_path, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
r = json.load(open(rec_path))['record']
obs_by = collections.defaultdict(list); ver_by = collections.defaultdict(list)
for o in r['observations']: obs_by[o['subject']].append(o)
for v in r['verdicts']: ver_by[v['subject']].append(v)
pre = 'glyph/%d/' % page
claims = [o for o in r['observations'] if o['quantity'] == 'claimed_area' and o['subject'].split('/')[1] == str(page)]
def area(o):
    a = o['detail'].get('area')
    if a: return a
    v = o['value']
    if isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v): return v
def gbox(s):
    for o in obs_by[s]:
        if o['quantity'] == 'glyph_box': return o
def last(s, q):
    vs = [v for v in ver_by[s] if v['quantity'] == q]
    return vs[-1] if vs else None
def pname(p, acc):
    m = re.match(r'([A-G])(-?\d)', p or '')
    if not m: return None
    return m.group(1) + {'b': 'b', '#': '#', 'bb': 'bb', '##': '##', 'x': '##', 'natural': '', None: ''}.get(acc, '?') + m.group(2)
bars = [(area(o), o['detail'].get('owner')) for o in claims if o['detail'].get('owner') == 'barline' and area(o)]
sp_of = {}
for s in obs_by:
    if s.startswith('cell/%d/' % page):
        for o in obs_by[s]:
            if o['quantity'] == 'cell_ink_pieces': sp_of[s] = o['detail'].get('staff_space_page_px')
heads = collections.defaultdict(list); accs = collections.defaultdict(list)
for s in sorted(s for s in obs_by if s.startswith(pre)):
    g = gbox(s)
    if not g: continue
    p = s.split('/'); cell = tuple(int(x) for x in p[2:5])
    cls = g['value'][0]; bb = g['detail']['bbox_page_px']
    if cls.startswith('notehead'):
        nn = last(s, 'notehead_is_not_a_notehead'); pv = last(s, 'pitch')
        if nn and nn['value'] is False and pv and pv['value']:
            av = last(s, 'accidental')
            heads[cell].append(dict(sub=s, bbox=bb, conf=g['score'], pitch=pv['value'], acc=av and av['value'], acc_by=av and av['decider'], acc_reason=av and av['reason'],
                                    acc_glyph=(av and av['detail'].get('accidental_glyph')), cls=cls))
    elif re.match(r'accidental', cls):
        ow = last(s, 'accidental_owner'); na = last(s, 'accidental_is_not_an_accidental')
        accs[cell].append(dict(sub=s, cls=cls, conf=g['score'], bbox=bb, owner=ow and (ow['outcome'], ow['value'], ow['reason']), notacc=na and (na['value'], na['reason'])))
keys = {}
for s in ver_by:
    if s.startswith('staff/%d/' % page):
        k = last(s, 'key_signature')
        if k: keys[s] = (k['value'], k['reason'], k['outcome'])
items = [i for i in json.load(open(bt_path))['items'] if i['kind'] == 'pitch' and i['page'] == page]
res = []
for cell, hs in heads.items():
    sy, sf, ce = cell
    sp = sp_of.get('cell/%d/%d/%d/%d' % (page, sy, sf, ce)) or 15.75
    for h in hs:
        b = h['bbox']; yc = (b[1] + b[3]) / 2
        left = [a for a, own in bars if a[2] <= b[0] + 2 * sp and a[1] - 2 * sp <= yc <= a[3] + 2 * sp and a[2] >= b[0] - 12 * sp]
        bl = max(left, key=lambda a: a[2]) if left else None
        written = pname(h['pitch'], h['acc'])
        its = [i for i in items if (i['system'], i['staff'], i['cell']) == cell and i['got'] == written]
        h.update(cell=cell, sp=sp, barline_x1=bl and bl[2], room_sp=bl and (b[0] - bl[2]) / sp, written=written,
                 key=keys.get('staff/%d/%d/%d' % (page, sy, sf)), truth=[(i['truth'], i['verdict'], i['sub'], i['flag'], i.get('loss')) for i in its])
        res.append(h)
json.dump(dict(heads=res, accs={'%d/%d/%d' % c: v for c, v in accs.items()}), open(out, 'w'))
print(len(res), 'heads', sum(len(v) for v in accs.values()), 'accidental boxes')
