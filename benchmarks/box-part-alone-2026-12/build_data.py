"""2.515 data: the user-labeled-distill25 mix (v1-v4 2x dense + v13-v22; every kind has a box target: human boxes plus production's
own boxes where no human box overlaps) + the usable stacked pairs (2.509 pairs.json; the distill25 copy of a pair cell when one exists,
else the user-labeled file), repeated to 120 entries as 2.509's `all` arm.  NEVER-TRAIN pages removed BY PAGE:
  held-out.json (Brahms 317803 idx 0, 1; Litolff 984073 idx 2, 3; Simrock 405834 idx 4) and the frozen sample
  (Litolff 984073 idx 1, 4, 6, 8, 9, 10, 11, 16; Brahms 317803 idx 1, 4, 5, 8, 12, 14, 19, 25).
Each cell's page comes from TWO sources that must agree where both exist: the version's own manifest (2.509 build_arms.manifest_pages) and
leakage_guard.manifest_index (every benchmarks/**/*cells*.json).  A cell neither can place is dropped and counted (never assumed clean).
Then the cells are shown at the INFERENCE scale: each resized by 16 / its own staff space (2.110 shown_space.measure_space, one ruler),
cells narrower than 500 px dropped (2.110, Sean 2026-10-13), a >640-wide piece tiled 640 wide (box kept if >= 50% inside), and the pieces
SHELF-PACKED onto 640x640 canvases (2.110 build_packed.py: no single cell on a mostly-white canvas).  Trained at imgsz 640 => the loader's
letterbox ratio is 1.
    python3 build_data.py PAIRS_JSON OUTDIR
"""
import sys, os, re, json, glob, random, hashlib, collections
from pathlib import Path
import cv2, numpy as np, yaml
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(REPO / 'benchmarks/omr-second-detector-2026-10'))
from shown_space import measure_space
import leakage_guard as LG

MAIN = '/Users/seanjohnson/Desktop/ReEngrave'
UL = MAIN + '/data/user-labeled'; D25 = MAIN + '/data/user-labeled-distill25'
DENSE = ['v1-2026-05-18-orchestral', 'v2-2026-06-08-beet5', 'v3-2026-06-09-mahler5', 'v4-2026-06-10-la-mer']
HOLLOW = ['v13-2026-09-03-complete-v7-beet5-bolero', 'v14-2026-09-03-complete-litolff', 'v15-2026-09-03-complete-peters', 'v16-2026-09-03-complete-eulenburg',
          'v17-2026-09-03-complete-simrock', 'v18-2026-09-03-complete-breitkopf', 'v19-2026-09-03-complete-mahler1', 'v20-2026-09-03-complete-elgar1',
          'v21-2026-09-03-complete-lamer', 'v22-2026-09-04-simrock-dense']
NEVER = {('imslp317803', p) for p in (0, 1, 4, 5, 8, 12, 14, 19, 25)} | {('imslp984073', p) for p in (1, 2, 3, 4, 6, 8, 9, 10, 11, 16)} | {('imslp405834', 4)}
PAIR_ENTRIES = 120
S = 640; MIN_W = 500; TARGET = 16.0
CLASSES = json.load(open(MAIN + '/tools/omr/training/deepscoresv2_208_classes.json'))


def is_val(v, stem): return int.from_bytes(hashlib.sha256(f'reengrave:{v}:{stem}'.encode()).digest()[:8], 'big') / 2 ** 64 < 0.15


def manifest_pages():
    out = {}
    for v in DENSE + HOLLOW:
        m = json.load(open(f'{UL}/{v}/metadata.json')); man = m['source']['manifest']
        d = json.load(open(MAIN + '/' + man)); cells = d if isinstance(d, list) else d.get('cells', d)
        if isinstance(cells, dict): cells = list(cells.values())
        for c in cells:
            mm = re.search(r'imslp(\d+)', os.path.basename(str(c.get('pdf', ''))).lower())
            out[(v, c['cell_id'])] = ('imslp' + mm.group(1) if mm else '?', int(c['page']))
    return out


def label_path(img): return re.sub(r'/images/([^/]+)\.(png|jpg)$', r'/labels/\1.txt', img)


def labels(img):
    return [l.split() for l in open(label_path(img)).read().splitlines() if l.strip() and int(l.split()[0]) < len(CLASSES)]


def pieces_of(img, sp):
    im = cv2.imread(img); h, w = im.shape[:2]; f = TARGET / sp
    nh, nw = max(1, round(h * f)), max(1, round(w * f))
    small = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_AREA)
    bx = [(int(c), (float(cx) - float(bw) / 2) * nw, (float(cy) - float(bh) / 2) * nh, (float(cx) + float(bw) / 2) * nw, (float(cy) + float(bh) / 2) * nh) for c, cx, cy, bw, bh in labels(img)]
    step = S * 3 // 4
    x0s = [0] if nw <= S else list(range(0, nw - S + 1, step)) + ([nw - S] if (nw - S) % step else [])
    out = []
    for x0 in x0s:
        tw = min(S, nw - x0); crop = small[:S, x0:x0 + tw]; hh = crop.shape[0]
        keep = []
        for c, a, b, a2, b2 in bx:
            ca, cb, cy0, cy1 = max(a, x0), min(a2, x0 + tw), max(b, 0), min(b2, hh)
            if cb <= ca or cy1 <= cy0 or (cb - ca) * (cy1 - cy0) < 0.5 * (a2 - a) * (b2 - b): continue
            keep.append((c, ca - x0, cy0, cb - x0, cy1))
        out.append((crop, keep))
    return out


def pack(pieces, out, tag):
    canvases = []
    def new(): return {'img': np.full((S, S, 3), 255, np.uint8), 'lines': [], 'x': 0, 'y': 0, 'rowh': 0}
    cur = new()
    for crop, keep in pieces:
        h, w = crop.shape[:2]
        if cur['x'] + w > S: cur['y'] += cur['rowh']; cur['x'] = 0; cur['rowh'] = 0
        if cur['y'] + h > S: canvases.append(cur); cur = new()
        x, y = cur['x'], cur['y']; cur['img'][y:y + h, x:x + w] = crop
        for c, a, b, a2, b2 in keep:
            X0, X1, Y0, Y1 = a + x, a2 + x, b + y, b2 + y
            cur['lines'].append(f'{c} {(X0 + X1) / 2 / S:.6f} {(Y0 + Y1) / 2 / S:.6f} {(X1 - X0) / S:.6f} {(Y1 - Y0) / S:.6f}')
        cur['x'] += w; cur['rowh'] = max(cur['rowh'], h)
    canvases.append(cur)
    names = []
    for i, cv in enumerate(canvases):
        nm = f'{tag}{i:04d}'
        cv2.imwrite(f'{out}/images/{nm}.png', cv['img']); open(f'{out}/labels/{nm}.txt', 'w').write('\n'.join(cv['lines']) + '\n')
        names.append(f'{out}/images/{nm}.png')
    fill = float(np.mean([(c['img'] < 250).any(axis=2).mean() for c in canvases]))
    return names, fill


def main():
    pairs = json.load(open(sys.argv[1])); out = sys.argv[2]
    os.makedirs(out + '/images', exist_ok=True); os.makedirs(out + '/labels', exist_ok=True)
    mp = manifest_pages(); gi = LG.manifest_index()
    rep = collections.Counter(); disagree = []
    def page_of(v, stem):
        a = mp.get((v, stem)); g = gi.get(stem); b = (g['edition'], g['page']) if g else None
        if a and a[0] == '?': a = None
        if a and b and a != b: disagree.append((v, stem, a, b))
        return a or b, a, b
    train, val = [], []
    pair_cells = {(v, c) for p in pairs for v, c in p['versions']}
    for v in DENSE + HOLLOW:
        for img in sorted(glob.glob(f'{D25}/{v}/images/*.png')):
            stem = Path(img).stem
            if not os.path.exists(label_path(img)): continue
            pg, a, b = page_of(v, stem)
            if pg is None: rep['unplaceable'] += 1; continue
            if pg in NEVER or (a in NEVER) or (b in NEVER): rep['never-train page'] += 1; continue
            if (v, stem) in pair_cells: rep['pair cell (added below)'] += 1; continue
            (val if is_val(v, stem) else train).append((img, v, stem, pg))
    dense = [t for t in train if t[1] in DENSE]; hol = [t for t in train if t[1] not in DENSE]
    base = dense * 2 + hol
    usable = [p for p in pairs if not p['held'] and (p['ed'], p['page']) not in NEVER]
    rep['pairs total'] = len(pairs); rep['pairs held (2.509)'] = sum(p['held'] for p in pairs)
    rep['pairs on frozen-sample pages'] = sum(1 for p in pairs if not p['held'] and (p['ed'], p['page']) in NEVER); rep['pairs usable'] = len(usable)
    cells = collections.OrderedDict()
    for p in usable:
        src = None
        for v, c in p['versions']:
            g = glob.glob(f'{D25}/{v}/images/{c}.png')
            if g and os.path.exists(label_path(g[0])): src = (g[0], v, c); break
        if src is None:
            v, c = p['versions'][0]; src = (glob.glob(f'{UL}/{v}/images/{c}.*')[0], v, c)
        cells.setdefault(src[0], dict(img=src[0], v=src[1], c=src[2], pg=(p['ed'], p['page']), npairs=0))['npairs'] += 1
    cl = list(cells.values())
    extra = [(cl[i % len(cl)]['img'], cl[i % len(cl)]['v'], cl[i % len(cl)]['c'], cl[i % len(cl)]['pg']) for i in range(PAIR_ENTRIES)]
    rep['pair cells'] = len(cl)
    # space + pieces
    spaces, shown = {}, []
    lg_vs_comb = []
    def space(img, stem):
        if img not in spaces:
            im = cv2.imread(img); m = measure_space(im)
            spaces[img] = None if (m is None or im.shape[1] < MIN_W) else m[0]
            g = gi.get(stem)
            if m and g and g.get('lines') and len(g['lines']) >= 5:
                lg_vs_comb.append(m[0] / float(np.median(np.diff(sorted(g['lines'])))))
        return spaces[img]
    def build(lst, tag):
        pcs, dropped = [], 0
        for img, v, stem, pg in lst:
            sp = space(img, stem)
            if sp is None: dropped += 1; continue
            for crop, keep in pieces_of(img, sp):
                pcs.append((crop, keep)); ms = measure_space(crop); shown.append(ms[0] if ms else None)
        random.Random(2515).shuffle(pcs)
        names, fill = pack(pcs, out, tag)
        return names, fill, len(pcs), dropped
    tr_names, tr_fill, tr_pcs, tr_drop = build(base + extra, 'tr')
    shown_tr = [s for s in shown if s]
    va_names, va_fill, va_pcs, va_drop = build(val, 'va')
    open(out + '/train.txt', 'w').write('\n'.join(tr_names) + '\n'); open(out + '/val.txt', 'w').write('\n'.join(va_names) + '\n')
    yaml.safe_dump(dict(path=out, train=out + '/train.txt', val=out + '/val.txt', nc=len(CLASSES), names={i: n for i, n in enumerate(CLASSES)}),
                   open(out + '/catalog.yaml', 'w'), sort_keys=False)
    pct = lambda a, q: round(float(np.percentile(a, q)), 1) if a else None
    man = dict(report=dict(rep), page_source_disagree=disagree[:20], n_disagree=len(disagree),
               train_cells=len(base) + len(extra), base_dense_x2=len(dense) * 2, base_hollow=len(hol), pair_entries=len(extra), val_cells=len(val),
               train_pieces=tr_pcs, train_cells_dropped_narrow_or_unmeasurable=tr_drop, train_canvases=len(tr_names), canvas_ink_fraction=round(tr_fill, 3),
               val_canvases=len(va_names),
               comb_vs_manifest_space_ratio=dict(n=len(lg_vs_comb), p10=pct(lg_vs_comb, 10), median=pct(lg_vs_comb, 50), p90=pct(lg_vs_comb, 90)),
               shown_space_of_pieces=dict(n=len(shown_tr), p10=pct(shown_tr, 10), median=pct(shown_tr, 50), p90=pct(shown_tr, 90),
                                          frac_8_22=round(sum(8 <= s <= 22 for s in shown_tr) / max(1, len(shown_tr)), 3)),
               train_pages=sorted({f'{t[3][0]}:{t[3][1]}' for t in base + extra}))
    json.dump(dict(train=[t[:3] for t in base + extra], val=[t[:3] for t in val]), open(out + '/sources.json', 'w'))
    json.dump(man, open(out + '/manifest.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in man.items() if k != 'train_pages'}, indent=1))


main()
