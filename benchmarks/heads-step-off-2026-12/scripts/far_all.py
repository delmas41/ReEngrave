"""Scratch 2.532: every far head on his pages: ledger verdict vs geometry vs his truth."""
import json, os, sys, re, collections
sys.path.insert(0, os.getcwd())
import xml.etree.ElementTree as ET
from tools.omr.staged import lane_report as L
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.record import Q, Subject, Outcome
plate, xml = sys.argv[1], sys.argv[2]
items = []
for f in sys.argv[3:]:
    items += [it for it in json.load(open(f))['items'] if it['kind'] == 'pitch' and it['verdict'] in ('right', 'wrong')]
rec = L.load_slices(L.sample_slice_dir(plate, '20261213-night')); rec['verdicts'] = []
log, _ = RR.rebuild_gather(rec); RR.run_stages(log)
root = ET.parse(xml).getroot()
ALT = {-2: 'bb', -1: 'b', 0: '', 1: '#', 2: 'x'}
by_glyph = {}
for el in root.iter('note'):
    mm = re.match(r'glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)', el.get('rg') or ''); p = el.find('pitch')
    if mm and p is not None:
        by_glyph[tuple(int(x) for x in mm.groups())] = p.findtext('step') + ALT[int(float(p.findtext('alter') or 0))] + p.findtext('octave')
pages = {it['page'] for it in items}
tally = collections.Counter(); rows = []
for v in log.all_verdicts():
    if v.quantity != Q.NOTEHEAD_POSITION: continue
    g = tuple(int(x) for x in v.subject.to_key().split('/')[1:])
    if g[0] not in pages or g not in by_glyph: continue
    written = by_glyph[g]
    its = [it for it in items if (it['page'], it['system'], it['staff'], it['cell']) == g[:4] and it['got'] == written]
    verdict = its[0]['verdict'] if its else 'no_truth'
    geo = (v.detail or {}).get('geometry_position')
    agree = (v.value == geo) if v.outcome == Outcome.DECIDED else None
    tally[(str(v.outcome).split('.')[-1], 'ledger==geo' if agree else 'ledger!=geo', verdict)] += 1
    if agree is False:
        rows.append((g, v.value, geo, (v.detail or {}).get('ledger_reason', '')[:60], written, verdict, its[0]['truth'] if its else None))
for k, n in sorted(tally.items()): print(k, n)
for r in rows: print(r)
