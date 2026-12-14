import sys, pickle, glob, re, json, collections
sys.path.insert(0, '.')
import numpy as np
import xml.etree.ElementTree as ET
from tools.omr.annotate import far_head_reader as FH
from tools.omr.staged import bar_truth as BT

def written_index(xml_path):
    """rg -> (onset_q, 'E5')"""
    root = ET.parse(xml_path).getroot()
    out = {}
    for part in root.findall('part'):
        div = 1
        for m in part.findall('measure'):
            d = m.findtext('attributes/divisions')
            if d: div = int(d)
            cur = 0.0; last_on = 0.0
            for el in m:
                if el.tag == 'backup': cur -= float(el.findtext('duration')) / div
                elif el.tag == 'forward': cur += float(el.findtext('duration')) / div
                elif el.tag == 'note':
                    dur = float(el.findtext('duration') or 0) / div
                    chord = el.find('chord') is not None
                    on = last_on if chord else cur
                    p = el.find('pitch')
                    if p is not None and el.get('rg'):
                        alt = int(float(p.findtext('alter') or 0))
                        out[el.get('rg')] = (round(on, 4), p.findtext('step') + p.findtext('octave'), alt)
                    if not chord:
                        last_on = on; cur += dur
    return out

def classify(sub, widx, truth_by_place):
    m = re.match(r'glyph/(\d+)/(\d+)/(\d+)/(\d+)/\d+$', sub)
    pg, sy, st, ce = (int(x) for x in m.groups())
    tb = truth_by_place.get((pg, sy, st, ce))
    if tb is None: return 'no truth bar'
    w = widx.get(sub)
    if w is None: return 'not written'
    on, pit, alt = w
    evs = []
    for voice in BT.parse_bar(tb['events']):
        t = 0.0
        for e in voice:
            evs.append((t, e)); t += e['dur_q'] or 0.0
    at = [e for (t, e) in evs if abs(t - on) < 1e-3 and not e['rest']]
    if not at: return 'truth: no note at that beat'
    pitches = [p for e in at for p in e['pitches']]
    names = [p['step'] + str(p['octave']) for p in pitches]
    if pit not in names: return 'truth: other pitch (written wrong)'
    if len(pitches) == 1: return 'single'
    # chord: adjacent seconds?
    idx = lambda n: 'CDEFGAB'.index(n[0]) + 7 * int(n[1:])
    mine = idx(pit)
    if any(abs(idx(n) - mine) == 1 for n in names if n != pit): return 'chord with a second'
    return 'chord (not a second)'

def run(dumpdir, xml, plate, pages):
    FH.AREA_SP2 = (0.0, 99.0)
    truth = BT.load_truth(plate)
    widx = written_index(xml) if xml else {}
    rows = []
    for pg in pages:
        d = pickle.load(open('%s/page_%d.pkl' % (dumpdir, pg), 'rb'))
        gray, heads, pb, sl = d['gray'], d['heads'], d['page_boxes'], d['staff_lines']
        ctx = FH.FarHeadPage(gray, heads, pb, sl, d['not_a_note'])
        tbp = {}
        for b in truth.get((plate, pg), []):
            p = b['place']; tbp[(pg, p['system'], p['staff'], p['cell'])] = b
        for h in heads:
            if not (0 <= h['pos'] <= 8) or FH.head_kind(h.get('cls')) != 'filled' or h['pos'] % 2: continue
            lines = FH.frame_lines_for_head(gray, h['global_lines'], h['box'])
            sp = (max(lines) - min(lines)) / 4.0
            hh = dict(h, spacing=sp)
            if not ctx._isolated(hh) or not FH._symbol_gate(gray, hh, pb): continue
            b = FH._head_blob(gray, h['box'], lines, sp, ctx.thickness)
            if not b['ok']: rows.append((pg, h['subject'], None, 'blob:' + b.get('reason', ''), None, None)); continue
            ms = FH._moments_shape(b['outer'])
            area = ms['area'] / sp ** 2
            mm = FH.measure_clean_head(gray, h['box'], lines, sp, ctx.thickness)
            cl = classify(h['subject'], widx, tbp) if tbp else 'NOT judged'
            rows.append((pg, h['subject'], round(area, 3), cl + ' | other-gates:' + (mm.get('reason') or 'ok'), round(ms['long_px'] / sp, 2), round(b['solidity'], 2)))
    return rows

if __name__ == '__main__':
    dumpdir, xml, plate = sys.argv[1], sys.argv[2], sys.argv[3]
    pages = [int(x) for x in sys.argv[4].split(',')]
    rows = run(dumpdir, xml if xml != '-' else None, plate, pages)
    pickle.dump(rows, open(sys.argv[5], 'wb'))
    by = collections.defaultdict(list)
    for r in rows:
        if r[2] is not None: by[(r[0], r[3])].append(r[2])
    for k in sorted(by):
        a = np.array(by[k]); print(k, len(a), 'min %.2f q1 %.2f med %.2f q3 %.2f max %.2f' % (a.min(), *np.percentile(a, [25, 50, 75]), a.max()), 'below1.45: %d' % (a <= 1.45).sum())
