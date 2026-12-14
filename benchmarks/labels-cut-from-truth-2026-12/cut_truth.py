"""2.510 -- training boxes for noteheads cut from Sean's bar truth and the head's own ink (STAGED; READ ONLY on the record).

For every note in his answered bars (data/hand-truth/bars, read with tools/omr/staged/bar_truth.py, imported, never edited):
  WHAT  -- his truth: pitch, onset, value (half / whole = hollow, whole = no stem), the other heads at the same onset;
  WHERE (y) -- his pitch on the staff's own lines read locally at the head's x; the clef is the one the record's RIGHT heads in that
           bar (else on that staff) agree on (a constant: written step + record position);
  WHERE (x) -- where to look only: the record's head the 2.448 scorer matched to this truth note (onset, then pitch); a truth note the
           record never wrote is looked for along the bar between its neighbours' x and taken only if exactly one head-sized ink
           sits at its step there;
  BOX   -- the head's own ink (cutter.cut_head), never the detector's box.
Outputs (OUT): cuts.tsv (every truth head: cut / refused and why), labels_page.txt (YOLO rows on the page raster, production class
space), summary.txt.  Uses the saved 12-13 night export (compare/rank/<plate>.tag-all.*) and the page rasters; no gather.
    python3 benchmarks/labels-cut-from-truth-2026-12/cut_truth.py OUT
"""
import sys, os, re, json, gzip, pathlib, collections, statistics as st
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parents[1]
sys.path.insert(0, str(WT)); sys.path.insert(0, str(HERE))
from tools.omr.staged import bar_truth as BT
import cutter as C

MAIN = pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave')
ROOT = MAIN / 'library/_shared-records'
RANK = ROOT / 'overnight-20261213-night/compare/rank'
CM = {'litolff': ROOT / 'cell-maps/55d95838e0709b92-dpi600/pages/p%03d.json.gz',
      'brahms': ROOT / 'cell-maps/be40c09fbd9f55f0-dpi600/pages/p%03d.json.gz'}
PDF = {'litolff': MAIN / 'library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
       'brahms': MAIN / 'library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
CACHE = pathlib.Path(os.environ.get('CUT_CACHE', '/private/tmp/claude-501/s/939606582134/scratchpad/c2510'))
PAGES = (('litolff', (2, 3)), ('brahms', (1,)))
CLS = {'noteheadBlackOnLine': 24, 'noteheadBlackInSpace': 26, 'noteheadHalfOnLine': 28, 'noteheadHalfInSpace': 30,
       'noteheadWholeOnLine': 32, 'noteheadWholeInSpace': 34}
L = 'CDEFGAB'
# the size of Sean's existing boxes, staff spaces (w, h), median (vs_hand.py part B, his cells; black = model boxes he audited).
# His hollow box is a fixed 1.19 x 1.00 on both plates (10-90%: 1.17-1.32 x 0.98-1.11): placed, not drawn to the ink.
HIS_SIZE = {('brahms', 'black'): (1.20, 1.00), ('brahms', 'hollow'): (1.19, 1.00), ('brahms', 'whole'): (1.70, 1.00),
            ('litolff', 'black'): (1.32, 1.18), ('litolff', 'hollow'): (1.19, 1.00), ('litolff', 'whole'): (1.70, 1.00)}


def raster(plate, page):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / ('%s%d.npz' % (plate, page))
    if not f.exists():
        from tools.omr import preprocessing as PP
        pi = PP.render_page(str(PDF[plate]), page, dpi=600)
        np.savez_compressed(f, ink=(pi.binary == 0), rgb=pi.rgb)
    z = np.load(f)
    return z['ink'], z['rgb']


def dia(name):
    m = re.match(r'([A-G])(bb|b|#|x|n)?(-?\d+)$', name)
    return int(m.group(3)) * 7 + L.index(m.group(1))


def host_pitch(p):
    if not p: return None
    m = re.match(r'([A-G])(-?1)?(\d)$', p)
    if not m: return None
    return m.group(1) + {'-1': 'b', '1': '#', None: ''}[m.group(2)] + m.group(3)


def frac(s):
    if '/' in str(s):
        a, b = str(s).split('/'); return float(a) / float(b)
    return float(s)


def truth_heads(bar):
    """his notes in a bar: one per printed head (two voices on one head = one, as the scorer counts), with the other heads at its onset"""
    voices = BT.parse_bar(bar['events'])
    out, seen = [], set()
    for vi, v in enumerate(voices):
        for t, e in zip(BT.onsets(v), v):
            t = round(t, 4)
            if e['rest']:
                continue
            for p in e['pitches']:
                nm = BT.pname(p['step'], p['octave'], p['alter'])
                k = (t, nm, e['dur_q'])
                if k in seen:
                    continue
                seen.add(k)
                out.append(dict(t=t, name=nm, q=e['dur_q'], type=e['type'], voice=vi, chord=len(e['pitches'])))
    for h in out:
        h['mates_d'] = [dia(o['name']) for o in out if o is not h and o['t'] == h['t']]
    return out


def kind_of(h):
    if h['type'] == 'whole':
        return 'whole'
    return 'hollow' if h['type'] == 'half' else 'black'


def run(OUT):
    OUT = pathlib.Path(OUT); OUT.mkdir(parents=True, exist_ok=True)
    truth = BT.load_truth(truth_dir=WT / 'data/hand-truth/bars')
    rows = []
    for plate, pages in PAGES:
        sc = BT.score_file((RANK / ('%s.tag-all.musicxml' % plate)).read_text(), plate, pages, truth=truth)
        items = sc['items']
        S = json.load(open(RANK / ('%s.tag-all.symbols.json' % plate)))
        hosts = collections.defaultdict(list)
        for h in S['hosts']:
            if h['kind'] == 'note' and h.get('rg') and h['page'] in pages:
                p = h['rg'].split('/')
                hosts[(int(p[1]), int(p[2]), int(p[3]), int(p[4]))].append(h)
        # truth note -> item -> host (the scorer's own matching, replayed as lane 2.505 did)
        it_by = collections.defaultdict(list)
        for it in items:
            if it['kind'] == 'pitch':
                it_by[(it['page'], it['system'], it['staff'], it['cell'], it['sub'])].append(it)
        used = set()
        for page in pages:
            ink, rgb = raster(plate, page)
            cmj = json.load(gzip.open(str(CM[plate]) % page))
            staves = cmj['staves']
            cells = {(c['v']['system_index'], c['v']['staff_index'], c['v']['measure_index']): c['v'] for c in cmj['cells']}
            bars = truth[(plate, page)]
            # clef constants from the record's RIGHT heads: written step + record position (steps down from the top line)
            const_cell, const_staff = collections.defaultdict(list), collections.defaultdict(list)
            plan = []
            for b in bars:
                pl = b['place']
                key = (page, pl['system'], pl['staff'], pl['cell'])
                sysi = pl['system']
                gl = sorted(s['staff_index'] for s in staves if s['system_index'] == sysi)
                if pl['staff'] >= len(gl):
                    continue
                gidx = gl[pl['staff']]
                st_ = [s for s in staves if s['system_index'] == sysi and s['staff_index'] == gidx][0]
                cv = cells.get((sysi, gidx, pl['cell']))
                if cv is None:
                    LLc = st_['line_ys']
                else:
                    LLc = [cv['bbox_page_px']['$t'][1] + v / cv['upscale_factor'] for v in cv['staff_line_ys_canonical']]
                sp_c = (LLc[4] - LLc[0]) / 4.0
                for h in truth_heads(b):
                    sub = 'beat %g %s' % (h['t'], h['name'])
                    its = it_by.get(key + (sub,), [])
                    it = its.pop(0) if its else None
                    host = None
                    if it and it['verdict'] in ('right', 'wrong') and it['got'] and it['got'] != 'a rest':
                        cand = [x for x in hosts[key] if host_pitch(x['pitch']) == it['got'] and abs(frac(x['onset']) - h['t']) < 1e-3
                                and x['rg'] not in used]
                        if not cand:
                            cand = [x for x in hosts[key] if host_pitch(x['pitch']) == it['got'] and x['rg'] not in used]
                        if cand:
                            host = cand[0]; used.add(host['rg'])
                    if host is not None and it['verdict'] == 'right':
                        box = host['box']
                        pos = (((box[1] + box[3]) / 2) - LLc[0]) / (sp_c / 2)
                        c_ = dia(h['name']) + int(round(pos))
                        const_cell[key].append(c_); const_staff[(page, sysi, pl['staff'])].append(c_)
                    plan.append(dict(plate=plate, page=page, key=key, bar=pl.get('bar'), staff_name=pl.get('staff_name'),
                                     gidx=gidx, LLc=LLc, sp_c=sp_c, t_line=float(np.median(st_.get('line_thickness_px') or [2.0])), cell_box=pl.get('cell_box_page_px'),
                                     h=h, item=it, host=host))
            for r in plan:
                k = r['key']
                cs = const_cell.get(k) or const_staff.get((k[0], k[1], k[2]))
                r['const'] = st.mode(cs) if cs else None
                r['ink'] = ink
            rows.extend(plan)
            del ink
    return rows


def place_and_cut(rows, size=None):
    """y from his step on the local lines; x from the matched head, else from the bar's ink at that step; then the cutter"""
    by_bar = collections.defaultdict(list)
    for r in rows:
        by_bar[(r['plate'],) + r['key']].append(r)
    for bk, rs in by_bar.items():
        for r in rs:
            h = r['h']
            r.update(cut=None, why='', xsrc='')
            if r['const'] is None:
                r['why'] = 'no_clef'; continue
            pos = r['const'] - dia(h['name'])
            r['pos'] = pos
            r['mates'] = [r['const'] - d - pos for d in h['mates_d']]
            ink = r['ink']
            if r['host'] is not None:
                b = r['host']['box']; cx = (b[0] + b[2]) / 2.0; r['xsrc'] = 'record'
            else:
                cx = None
            r['cx'] = cx
        # truth notes the record never wrote: look along the bar between the neighbours' x
        for r in rs:
            if r['cx'] is not None or r['why']:
                continue
            t = r['h']['t']
            known = sorted((o['h']['t'], o['cx']) for o in rs if o['cx'] is not None)
            lo = max([x for (tt, x) in known if tt < t] or [r['cell_box'][0]])
            hi = min([x for (tt, x) in known if tt > t] or [r['cell_box'][2]])
            same = [x for (tt, x) in known if tt == t]
            if same:
                lo, hi = min(same) - 1.6 * r['sp_c'], max(same) + 1.6 * r['sp_c']
            r['scan'] = (lo, hi)
        for r in rs:
            if r['why']:
                continue
            ink = r['ink']; sp = r['sp_c']
            if r['cx'] is None:
                lo, hi = r['scan']
                found = []
                for cx in np.arange(lo + 0.3 * sp, hi - 0.3 * sp, 0.25 * sp):
                    LL = C.local_lines(ink, cx, r['LLc'], sp)
                    yt = LL[0] + r['pos'] * (LL[4] - LL[0]) / 8.0
                    c = C.cut_head(ink, cx, yt, sp, LL, r['t_line'], r['h']['type'] in ('half', 'whole'), r['mates'], size=size)
                    if c['ok'] and all(abs((c['box'][0] + c['box'][2]) / 2 - (f['box'][0] + f['box'][2]) / 2) > 0.5 * sp for f in found):
                        found.append(c)
                # a head already claimed by a matched truth note is not this one
                taken = [o['cut']['box'] for o in rs if o.get('cut') and o['cut'].get('ok')]
                found = [f for f in found if not any(abs(f['box'][0] - tb[0]) < 0.4 * sp and abs(f['box'][1] - tb[1]) < 0.4 * sp for tb in taken)]
                if len(found) != 1:
                    r['why'] = 'no_place_record_missed' if not found else 'no_place_ambiguous'
                    continue
                r['cx'] = (found[0]['box'][0] + found[0]['box'][2]) / 2.0; r['xsrc'] = 'ink-scan'
            cx = r['cx']
            excl = (r['host']['box'][0], r['host']['box'][2]) if r['host'] is not None else (cx - 0.7 * sp, cx + 0.7 * sp)
            LL = C.local_lines(ink, cx, r['LLc'], sp, excl)
            spl = (LL[4] - LL[0]) / 4.0
            yt = LL[0] + r['pos'] * spl / 2.0
            r['LL'] = LL; r['yt'] = yt; r['spl'] = spl
            c = C.cut_head(ink, cx, yt, spl, LL, r['t_line'], r['h']['type'] in ('half', 'whole'), r['mates'], size=size)
            r['cut'] = c
            if not c['ok']:
                r['why'] = c['why']
    return rows


def plate_size(rows, plate):
    """the plate's head size: median cut of heads with no other head within three steps (sizing pass, no size checks)"""
    ws, hs = collections.defaultdict(list), collections.defaultdict(list)
    for r in rows:
        if r['plate'] != plate or not r.get('cut') or not r['cut']['ok'] or any(abs(d) <= 3 for d in r['mates']):
            continue
        b = r['cut']['box']; k = kind_of(r['h'])
        ws[k].append(b[2] - b[0]); hs[k].append(b[3] - b[1])
    return {k: (st.median(ws[k]), st.median(hs[k]), len(ws[k])) for k in ws}


def main(OUT):
    rows = run(OUT)
    # pass 1 (sizing) then pass 2 (checked against the plate's own head size, per kind)
    place_and_cut(rows, size=None)
    sizes = {pl: plate_size(rows, pl) for pl in ('litolff', 'brahms')}
    print('plate head sizes px (w, h, n):', sizes)
    for r in rows:
        k = kind_of(r['h'])
        sz = sizes[r['plate']].get(k) or sizes[r['plate']].get('hollow' if k == 'whole' else k)
        r['size'] = sz[:2] if sz else None
    by_size = collections.defaultdict(list)
    for r in rows:
        by_size[r['size']].append(r)
    for sz, rs in by_size.items():
        place_and_cut(rs, size=sz)
    write(rows, pathlib.Path(OUT), sizes)
    return rows


def category(r):
    h = r['h']; k = kind_of(h)
    st_ = [d for d in r.get('mates', []) if abs(d) in (1, 2)]
    if k in ('hollow', 'whole'):
        if any(d == 2 or d == 1 for d in r.get('mates', [])) and k == 'hollow':
            return 'stack-upper-hollow'          # a mate one or two steps BELOW: this head is the upper
        if any(d == -2 or d == -1 for d in r.get('mates', [])) and k == 'hollow':
            return 'stack-lower-hollow'
        return 'single-hollow' if k == 'hollow' else 'whole'
    beamed = bool(r['host'] and (r['host'].get('sub') or {}).get('beam'))
    if beamed or h['q'] < 1:
        return 'beamed-black'
    return 'stack-black' if st_ else 'black'


def write(rows, OUT, sizes):
    tsv = open(OUT / 'cuts.tsv', 'w')
    tsv.write('plate\tpage\tsystem\tstaff\tcell\tbar\tstaff_name\tbeat\tpitch\ttype\tcategory\tpos\tmates\txsrc\tresult\twhy\tfused\t'
              'x0\ty0\tx1\ty1\tsp\tcentre_off_sp\tcls\n')
    lab = open(OUT / 'labels_page.txt', 'w')
    lab.write('# plate page cls_id cls_name xc yc w h (normalised to the 600-dpi page raster render_page(pdf, page, 600)); x0 y0 x1 y1 px\n')
    lab2 = open(OUT / 'labels_page_his_size.txt', 'w')
    lab2.write('# as labels_page.txt, but each box is Sean\'s own box size (HIS_SIZE, sp) centred on the cut ink box\n')
    cnt = collections.Counter(); why = collections.Counter(); cat_c = collections.Counter(); cat_cut = collections.Counter()
    for r in rows:
        h = r['h']; c = r.get('cut') or {}
        ok = bool(c.get('ok')) and not r['why']
        cat = category(r)
        cnt['all'] += 1; cat_c[cat] += 1
        cls = ''
        if ok:
            cnt['cut'] += 1; cat_cut[cat] += 1
            k = kind_of(h)
            online = r['pos'] % 2 == 0
            nm = {'black': 'noteheadBlack', 'hollow': 'noteheadHalf', 'whole': 'noteheadWhole'}[k] + ('OnLine' if online else 'InSpace')
            cls = nm
            b = c['box']; Hh, Ww = r['ink'].shape
            lab.write('%s %d %d %s %.6f %.6f %.6f %.6f %d %d %d %d\n' % (r['plate'], r['page'], CLS[nm], nm, (b[0] + b[2]) / 2 / Ww,
                      (b[1] + b[3]) / 2 / Hh, (b[2] - b[0]) / Ww, (b[3] - b[1]) / Hh, *b))
            hw, hh = HIS_SIZE[(r['plate'], k)]; spl = r['spl']
            lab2.write('%s %d %d %s %.6f %.6f %.6f %.6f\n' % (r['plate'], r['page'], CLS[nm], nm, (b[0] + b[2]) / 2 / Ww, (b[1] + b[3]) / 2 / Hh,
                       hw * spl / Ww, hh * spl / Hh))
        else:
            why[r['why'] or 'unknown'] += 1
        b = c.get('box') or ['', '', '', '']
        k = r['key']
        tsv.write('\t'.join(str(x) for x in (r['plate'], r['page'], k[1], k[2], k[3], r['bar'], r['staff_name'], h['t'], h['name'], h['type'], cat,
                  r.get('pos', ''), ','.join(map(str, r.get('mates', []))), r.get('xsrc', ''), 'cut' if ok else 'refused', r['why'],
                  c.get('fused', ''), *b, round(r.get('spl', r['sp_c']), 2),
                  round(c['centre_off'], 3) if 'centre_off' in c else '', cls)) + '\n')
    s = ['plate head sizes px (w, h, n): %s' % sizes,
         'truth heads %d, cut %d (%.1f%%), refused %d' % (cnt['all'], cnt['cut'], 100.0 * cnt['cut'] / max(1, cnt['all']), cnt['all'] - cnt['cut']),
         'refused by reason: %s' % dict(why.most_common()),
         'by category (cut / all): %s' % {k: '%d/%d' % (cat_cut[k], v) for k, v in sorted(cat_c.items())}]
    by_plate = collections.Counter((r['plate'], bool(r.get('cut') and r['cut'].get('ok') and not r['why'])) for r in rows)
    s.append('by plate: %s' % dict(by_plate))
    (OUT / 'summary.txt').write_text('\n'.join(s) + '\n')
    print('\n'.join(s))


if __name__ == '__main__':
    import pickle
    rows = main(sys.argv[1])
    for r in rows:
        r.pop('ink', None)
    pickle.dump(rows, open(CACHE / 'rows.pkl', 'wb'))
