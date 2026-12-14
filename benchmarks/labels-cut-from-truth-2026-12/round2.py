"""2.510 round 2 -- the label is Sean's convention, not an ink box.

  centre y = his TRUTH STEP on the staff's own lines read at the head's x (never from fused ink);
  centre x = the head's own ink column at that step (the round-1 ink box where it cut; else the run of head ink in the step's core
             rows that holds the record's x, split at its narrowest columns if two heads touch);
  size     = his box size for that class on that plate, measured from his labels (HIS_SIZE in cut_truth.py, vs_hand.py part B).
Refused, never guessed: no clef; the record missed the note and no single candidate fits; no head ink at the step; no x column.
THE INK CHECK (flags, does not move the label): on each side of the head with no other truth head within two steps, the head's solid
ink edge must sit within a third of a space of where a head at the stated step puts it (step -/+ half the plate's head height).
A wrong truth step therefore surfaces as a flag (and is refused in the control run).
    python3 round2.py OUT [--control N]
"""
import sys, pathlib, pickle, random, collections, statistics as st
import numpy as np
from scipy import ndimage as ndi
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cutter as C, cut_truth as CT

THIRD = 1 / 3.0


def solid_profile(ink, cx, yt, sp, LL, t):
    """the head's solid ink (bare lines and stems away, holes filled) in its core columns (cx +- 0.25 sp): (rows, y0)"""
    m, x0, y0 = C.head_ink(ink, cx, yt, sp, C.all_lines(LL), t, half_w=1.6, half_h=2.2)
    solid = ndi.binary_fill_holes(ndi.binary_closing(m, structure=np.ones((3, 3))) | m)
    c0, c1 = int(cx - 0.25 * sp) - x0, int(cx + 0.25 * sp) - x0 + 1
    prof = solid[:, max(0, c0):max(1, c1)].mean(axis=1) >= 0.5
    return prof, y0, (solid, m), x0   # the SOLID (hole filled) for a hollow head's column, the ink itself for a black head


def ink_run(prof, y0, yt, sp):
    rows = np.nonzero(prof)[0]
    if not len(rows):
        return None
    i = int(round(yt)) - y0
    near = rows[np.argmin(abs(rows - i))]
    if abs(near - i) > 0.3 * sp:
        return None
    a = near
    while a > 0 and prof[a - 1]: a -= 1
    b = near
    while b < len(prof) - 1 and prof[b + 1]: b += 1
    return a + y0, b + y0 + 1


def x_column(m, x0, y0, cx, yt, sp, w_his):
    """the run of head ink along the step's core rows (yt +- 0.3 sp) that holds cx, split at its narrowest columns if too wide"""
    r0, r1 = int(yt - 0.3 * sp) - y0, int(yt + 0.3 * sp) - y0 + 1
    core = m[max(0, r0):max(1, r1)]
    prof = core.sum(axis=0).astype(float)
    cols = prof > 0
    c = int(round(cx)) - x0
    if not (0 <= c < len(cols)):
        return None
    idx = np.nonzero(cols)[0]
    if not len(idx):
        return None
    if not cols[c]:
        near = idx[np.argmin(abs(idx - c))]
        if abs(near - c) > 0.5 * sp:
            return None
        c = near
    a = c
    while a > 0 and cols[a - 1]: a -= 1
    b = c
    while b < len(cols) - 1 and cols[b + 1]: b += 1
    b += 1
    if b - a > 1.4 * w_his:
        sm = np.convolve(prof, np.ones(3) / 3, 'same')
        lo = [k for k in range(a + 1, c) if sm[k] <= sm[k - 1] and sm[k] <= sm[k + 1] and sm[k] < 0.5 * sm[c]]
        hi = [k for k in range(c + 1, b - 1) if sm[k] <= sm[k - 1] and sm[k] <= sm[k + 1] and sm[k] < 0.5 * sm[c]]
        a2 = lo[-1] + 1 if lo else a
        b2 = hi[0] if hi else b
        if b2 - a2 > 1.4 * w_his or b2 - a2 < 0.5 * w_his:
            return None
        a, b = a2, b2
    if b - a < 0.4 * w_his:
        return None
    return (a + b) / 2.0 + x0


def label_row(r, ink, head_h_sp, edges=None):
    """round-2 label for one truth head; returns dict(ok, why, cx, cy, flags)"""
    if r['why'] in ('no_clef', 'no_place_record_missed', 'no_place_ambiguous'):
        return dict(ok=False, why=r['why'])
    sp = r['spl']; yt = r['yt']; LL = r['LL']; k = CT.kind_of(r['h'])
    w_his = CT.HIS_SIZE[(r['plate'], k)][0] * sp
    c1 = r.get('cut') or {}
    prof, py0, m, mx0 = solid_profile(ink, r['cx'], yt, sp, LL, r['t_line'])
    run = ink_run(prof, py0, yt, sp)
    if run is None:
        return dict(ok=False, why='no_ink_at_step')
    if c1.get('ok') and not r['why']:
        cx = (c1['box'][0] + c1['box'][2]) / 2.0; xsrc = 'ink_box'
    else:
        w_ink = r['size'][0] if r.get('size') else w_his      # the plate's own head width (round-1 sizing pass), not his box
        cx = x_column(m[0] if k in ('hollow', 'whole') else m[1], mx0, py0, r['cx'], yt, sp, w_ink); xsrc = 'ink_column'
        if cx is None:
            return dict(ok=False, why='no_x_column')
    # the ink check on the free sides (no truth head within two steps on that side)
    up_mate = any(d in (-1, -2) for d in r['mates']); dn_mate = any(d in (1, 2) for d in r['mates'])
    prof2, py2, _, _ = solid_profile(ink, cx, yt, sp, LL, r['t_line'])
    run2 = ink_run(prof2, py2, yt, sp) or run
    half = head_h_sp / 2.0 * sp
    e_top, e_bot = (edges if edges else (-head_h_sp / 2.0, head_h_sp / 2.0))
    flags = []
    checked = 0
    if not up_mate:
        checked += 1
        if abs(run2[0] - (yt + e_top * sp)) > THIRD * sp:
            flags.append('top_off_%+.2f' % ((run2[0] - (yt + e_top * sp)) / sp))
    if not dn_mate:
        checked += 1
        if abs(run2[1] - (yt + e_bot * sp)) > THIRD * sp:
            flags.append('bottom_off_%+.2f' % ((run2[1] - (yt + e_bot * sp)) / sp))
    if checked == 0:
        flags.append('unchecked_both_sides_stacked')
    if c1.get('white') is not None:
        hol = k in ('hollow', 'whole')
        if hol and c1['white'] < 0.07:
            flags.append('truth_hollow_ink_black')
        if not hol and c1['white'] > 0.10:
            flags.append('truth_black_ink_white')
    return dict(ok=True, why='', cx=cx, cy=yt, xsrc=xsrc, flags=flags, run=run2,
                ink_flag=any(f.startswith(('top_off', 'bottom_off')) for f in flags))


def head_heights(rows):
    """plate head height (sp) per kind: median ink-run height of heads with no other head within three steps"""
    hs = collections.defaultdict(list)
    for r in rows:
        if r.get('cut') and r['cut'].get('ok') and not r['why'] and not any(abs(d) <= 3 for d in r['mates']):
            b = r['cut']['box']; hs[(r['plate'], CT.kind_of(r['h']))].append((b[3] - b[1]) / r['spl'])
    return {k: st.median(v) for k, v in hs.items()}


def build(OUT, control=0, seed=2510):
    rows = CT.run(OUT)
    moved = []
    if control:
        rnd = random.Random(seed)
        pool = [r for r in rows if r['h']['type'] in ('half',)] + [r for r in rows if r['h']['type'] not in ('half', 'whole')]
        cand = [r for r in pool if r['const'] is not None]
        pick = rnd.sample([r for r in cand if r['h']['type'] == 'half'], 3) + rnd.sample([r for r in cand if r['h']['type'] != 'half'], control - 3)
        for r in pick:
            d = rnd.choice((-1, 1))     # the truth's pitch written one step up (+1) or down (-1); everything else as he gave it
            old = CT.dia(r['h']['name'])
            L_ = 'CDEFGAB'; i = L_.index(r['h']['name'][0]) + d; octv = int(r['h']['name'][-1]) + (1 if i > 6 else -1 if i < 0 else 0)
            r['h'] = dict(r['h'], name=L_[i % 7] + str(octv))
            for o in rows:
                if o is not r and o['key'] == r['key'] and o['plate'] == r['plate'] and o['h']['t'] == r['h']['t']:
                    md = list(o['h']['mates_d'])
                    if old in md:
                        md[md.index(old)] = CT.dia(r['h']['name'])
                    o['h'] = dict(o['h'], mates_d=md)
            r['moved'] = d
            moved.append(r)
    CT.place_and_cut(rows, size=None)
    sizes = {pl: CT.plate_size(rows, pl) for pl in ('litolff', 'brahms')}
    for r in rows:
        k = CT.kind_of(r['h'])
        sz = sizes[r['plate']].get(k) or sizes[r['plate']].get('hollow' if k == 'whole' else k)
        r['size'] = sz[:2] if sz else None
    by = collections.defaultdict(list)
    for r in rows:
        by[r['size']].append(r)
    for sz, rs in by.items():
        CT.place_and_cut(rs, size=sz)
    hh = head_heights(rows)
    for r in rows:
        k = CT.kind_of(r['h'])
        r['lab'] = label_row(r, r['ink'], hh.get((r['plate'], k)) or hh.get((r['plate'], 'black')))
    # where a head's free edge sits from its step on THIS plate, per kind: the median over the labelled heads' free sides (the step is
    # Sean's; the edge is the print's).  Second pass checks every head against it.
    ed = collections.defaultdict(lambda: ([], []))
    for r in rows:
        L = r['lab']
        if not L['ok'] or r.get('moved'):
            continue
        k = 'hollow' if CT.kind_of(r['h']) == 'whole' else CT.kind_of(r['h'])
        if not any(x in (-1, -2) for x in r['mates']): ed[(r['plate'], k)][0].append((L['run'][0] - r['yt']) / r['spl'])
        if not any(x in (1, 2) for x in r['mates']): ed[(r['plate'], k)][1].append((L['run'][1] - r['yt']) / r['spl'])
    edges = {k: (st.median(a), st.median(b)) for k, (a, b) in ed.items() if a and b}
    for r in rows:
        k = 'hollow' if CT.kind_of(r['h']) == 'whole' else CT.kind_of(r['h'])
        r['lab'] = label_row(r, r['ink'], hh.get((r['plate'], k)) or hh.get((r['plate'], 'black')), edges.get((r['plate'], k)))
    hh['edges'] = {k: (round(a, 2), round(b, 2)) for k, (a, b) in edges.items()}
    return rows, moved, hh


def write(rows, OUT, hh):
    OUT = pathlib.Path(OUT); OUT.mkdir(parents=True, exist_ok=True)
    f = open(OUT / 'labels2.tsv', 'w')
    f.write('plate\tpage\tsystem\tstaff\tcell\tbar\tstaff_name\tbeat\tpitch\tcategory\tround1\tround2\twhy\txsrc\tcls\tcx\tcy\tw\th\tflags\n')
    y = open(OUT / 'labels2_page.txt', 'w')
    y.write('# plate page cls_id cls_name xc yc w h  (normalised to the 600-dpi render_page raster; Sean\'s box size, centre = truth step, ink x)\n')
    for r in rows:
        L = r['lab']; k = CT.kind_of(r['h']); cat = CT.category(r)
        r1 = 'cut' if (r.get('cut') and r['cut'].get('ok') and not r['why']) else 'refused:' + (r['why'] or '?')
        cls = w = h = ''
        if L['ok'] and not L.get('ink_flag'):
            nm = {'black': 'noteheadBlack', 'hollow': 'noteheadHalf', 'whole': 'noteheadWhole'}[k] + ('OnLine' if r['pos'] % 2 == 0 else 'InSpace')
            hw, hh_ = CT.HIS_SIZE[(r['plate'], k)]
            w, h = hw * r['spl'], hh_ * r['spl']; cls = nm
            Hh, Ww = r['ink'].shape
            y.write('%s %d %d %s %.6f %.6f %.6f %.6f\n' % (r['plate'], r['page'], CT.CLS[nm], nm, L['cx'] / Ww, L['cy'] / Hh, w / Ww, h / Hh))
        kk = r['key']
        f.write('\t'.join(str(v) for v in (r['plate'], r['page'], kk[1], kk[2], kk[3], r['bar'], r['staff_name'], r['h']['t'], r['h']['name'], cat,
                r1, ('held:ink_check' if L.get('ink_flag') else 'label') if L['ok'] else 'refused', L.get('why', ''), L.get('xsrc', ''), cls,
                round(L['cx'], 1) if L['ok'] else '', round(L['cy'], 1) if L['ok'] else '', round(w, 1) if w else '', round(h, 1) if h else '',
                ','.join(L.get('flags', [])))) + '\n')


def summary(rows, hh):
    out = ['plate head heights (sp) for the ink check: %s' % {k: (round(v, 2) if isinstance(v, float) else v) for k, v in hh.items()}]
    n = len(rows); ok = sum(r['lab']['ok'] for r in rows)
    held = sum(1 for r in rows if r['lab']['ok'] and r['lab'].get('ink_flag'))
    out.append('ink check holds %d labelled heads out of the training file -> clean labels %d (%.1f%%)' % (held, ok - held, 100.0 * (ok - held) / n))
    out.append('truth heads %d, labelled %d (%.1f%%), refused %d: %s' % (n, ok, 100.0 * ok / n, n - ok,
               dict(collections.Counter(r['lab']['why'] for r in rows if not r['lab']['ok']).most_common())))
    cat = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        c = cat[CT.category(r)]; c[0] += 1; c[1] += r['lab']['ok']; c[2] += bool(r['lab'].get('ink_flag'))
    out.append('by category (labelled/all; held by the ink check; clean): ' + '; '.join('%s %d/%d (%.0f%%) held %d clean %.0f%%' % (k, v[1], v[0], 100.0 * v[1] / v[0], v[2], 100.0 * (v[1] - v[2]) / v[0])
               for k, v in sorted(cat.items())))
    rec = collections.Counter()
    for r in rows:
        r1ok = r.get('cut') and r['cut'].get('ok') and not r['why']
        if not r1ok:
            rec[(r['why'] or '?', 'recovered' if r['lab']['ok'] else 'still refused:' + r['lab']['why'])] += 1
    out.append('round-1 refusals -> round 2: %s' % dict(sorted(rec.items())))
    rec2 = collections.Counter()
    for r in rows:
        r1ok = r.get('cut') and r['cut'].get('ok') and not r['why']
        if not r1ok:
            rec2[(CT.category(r), r['lab']['ok'])] += 1
    out.append('round-1 refusals recovered by category (recovered / was refused): %s' % {
        k: '%d/%d' % (rec2[(k, True)], rec2[(k, True)] + rec2[(k, False)]) for k in sorted(set(c for c, _ in rec2))})
    fl = collections.Counter(f.split('_off')[0] if '_off' in f else f for r in rows if r['lab']['ok'] for f in r['lab']['flags'])
    out.append('flags on labelled heads: %s' % dict(fl))
    return out


if __name__ == '__main__':
    OUT = sys.argv[1]
    ctl = int(sys.argv[sys.argv.index('--control') + 1]) if '--control' in sys.argv else 0
    rows, moved, hh = build(OUT, control=ctl)
    if ctl:
        lines = ['CONTROL: %d truth notes moved one step' % len(moved)]
        for r in moved:
            L = r['lab']
            lines.append('  %s p%d %s bar %s beat %g %s (truth written %+d step; %s): %s' % (r['plate'], r['page'], r['staff_name'], r['bar'], r['h']['t'],
                         r['h']['name'], r['moved'], CT.category(r), ('REFUSED ' + L['why']) if not L['ok'] else
                         ('FLAGGED ' + ','.join(L['flags'])) if L.get('ink_flag') else ('SILENT LABEL ' + ','.join(L['flags']))))
        pathlib.Path(OUT, 'control.txt').write_text('\n'.join(lines) + '\n'); print('\n'.join(lines))
    else:
        write(rows, OUT, hh)
        s = summary(rows, hh)
        pathlib.Path(OUT, 'summary2.txt').write_text('\n'.join(s) + '\n'); print('\n'.join(s))
        for r in rows:
            r.pop('ink', None)
        pickle.dump(rows, open(CT.CACHE / 'rows2.pkl', 'wb'))
