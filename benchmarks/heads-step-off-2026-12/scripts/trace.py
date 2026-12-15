"""Scratch probe 2.532: re-adjudicate the night slices for the truth pages, then for each step-off item dump the record's story."""
import json, os, sys, pickle, pathlib, re
sys.path.insert(0, os.getcwd())
import xml.etree.ElementTree as ET
from tools.omr.staged import lane_report as L
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.bar_truth import pitch_distance

plate, xml, out = sys.argv[1], sys.argv[2], sys.argv[3]
items = []
for f in sys.argv[4:]:
    d = json.load(open(f))
    for it in d['items']:
        if it['kind'] == 'pitch' and it['verdict'] == 'wrong' and it['got'] != 'a rest':
            st, _ = pitch_distance(it['truth'], it['got'])
            if st in (1, 2):
                it['steps'] = st
                items.append(it)

d = L.sample_slice_dir(plate, '20261213-night')
rec = L.load_slices(d)
rec['verdicts'] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)

# written notes by cell
root = ET.parse(xml).getroot()
ALT = {-2: 'bb', -1: 'b', 0: '', 1: '#', 2: 'x'}
notes = {}
for part in root.iter('part'):
    for m in part.iter('measure'):
        for el in m.iter('note'):
            rg = el.get('rg') or ''
            mm = re.match(r'glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)', rg)
            p = el.find('pitch')
            if not mm or p is None:
                continue
            name = p.findtext('step') + ALT[int(float(p.findtext('alter') or 0))] + p.findtext('octave')
            notes.setdefault(name, []).append((tuple(int(x) for x in mm.groups()), el.get('color')))

def dump_rows(q, s):
    try:
        return [dict(id=r.id, value=r.value, reader=getattr(r, 'reader', None), detail=r.detail) for r in log.rows(q, s)]
    except Exception as e:
        return str(e)

res = []
for it in items:
    cands = [g for g, col in notes.get(it['got'], []) if g[0] == it['page']]
    near = [g for g in cands if g[1] == it['system'] and g[2] == it['staff'] and g[3] == it['cell']]
    if not near:
        near = [g for g in cands if g[1] == it['system'] and g[3] == it['cell']]
    rows = []
    for g in near:
        s = Subject.from_key('glyph/%d/%d/%d/%d/%d' % g)
        v = {}
        for qn in ('PITCH', 'NOTEHEAD_POSITION', 'GLYPH_OWNER', 'NOTEHEAD_IS_NOT_A_NOTEHEAD'):
            q = getattr(Q, qn)
            vs = log.verdicts(q, s)
            v[qn] = [dict(value=x.value, decider=x.decider, reason=x.reason, outcome=str(x.outcome),
                          cands=[(c.value, c.weight) if hasattr(c, 'weight') else str(c) for c in (x.candidates or ())],
                          detail=x.detail) for x in vs]
        rows.append(dict(glyph=g, box=dump_rows(Q.GLYPH_BOX, s), pos=dump_rows(Q.NOTEHEAD_STAFF_POSITION, s),
                         far=dump_rows(Q.FAR_HEAD_LEDGER_POSITION, s), verdicts=v))
    staff = Subject.from_key('staff/%d/%d/%d' % (it['page'], it['system'], it['staff']))
    clef = [dict(value=x.value, reason=x.reason, outcome=str(x.outcome)) for x in log.verdicts(Q.CLEF, staff)] if hasattr(Q, 'CLEF') else None
    res.append(dict(item=it, written=rows, clef=clef, lines=dump_rows(Q.STAFF_LINES, staff)))
json.dump(res, open(out, 'w'), default=str, indent=1)
print('items', len(items), 'traced', sum(1 for r in res if r['written']))
