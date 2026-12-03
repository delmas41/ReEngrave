import json
W = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a517bbe7a278d23eb/out/lane-report/land-on/short/work/"
d = json.load(open(W + "litolff.off.gathered.record.json"))
o = d['record']['observations']
strokes = {}
heads = {}
accs = {}
for x in o:
    if x['quantity'] == 'page_stroke':
        dt = x['detail']
        strokes.setdefault(x['subject'], []).append((dt['ordinal'], x['value'], dt['bbox_page_px'], dt.get('staff_space_local_px') or 15.8, dt.get('length_spaces') or 0, dt.get('fill') or 0))
    elif x['reader'] == 'detector' and x['quantity'] == 'glyph_box':
        pg = x['subject'].split('/')[1]
        b = x['detail']['bbox_page_px']
        c = x['value'][0]
        if c.lower().startswith('notehead') and x['score'] >= 0.25:
            heads.setdefault('page/' + pg, []).append(b)
        if c.lower().startswith('accidental') or c.lower().startswith('key'):
            accs.setdefault('page/' + pg, []).append(b)


def ov(a, b):
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    return ix > 0 and iy > 0


for pg in ('page/2', 'page/4', 'page/8'):
    n = 0
    for (ordn, kind, b, sp, ln, fill) in strokes.get(pg, []):
        if kind != 'blob':
            continue
        h, w = (b[3] - b[1]) / sp, (b[2] - b[0]) / sp
        if not (3.4 <= h <= 6.0 and 1.4 <= w <= 2.8):
            continue
        hd = [hb for hb in heads.get(pg, []) if 0 <= (hb[0] - b[2]) / sp <= 2.5 and b[1] - 0.5 * sp <= (hb[1] + hb[3]) / 2 <= b[3] + 0.5 * sp]
        if not hd:
            continue
        boxed = any(ov(b, a) for a in accs.get(pg, []))
        print(pg, ordn, [round(v) for v in b], 'h_sp %.2f w_sp %.2f fill %.2f' % (h, w, fill), 'accidental box overlaps' if boxed else 'NO accidental box', len(hd), 'heads right')
