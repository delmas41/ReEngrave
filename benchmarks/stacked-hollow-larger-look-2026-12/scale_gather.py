"""2.506 stage 1: run the SAME production note detector on Sean's cells at staff spaces 16 (as shipped, detect()), 16/20/24/32 (detect_view, whole cell, no crop, no staff erasure).
Writes detections.pkl: {(page,system,staff_abs,cell): {'sp':..,'ys':..,'arms':{arm:[(bbox,name,conf)]}}} for every cell the chords and never-side need. Detector only, CPU, conf 0.25."""
import sys, os, csv, glob, pickle, time, random, re
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abe8ff6ebd7e57f5d')
import truth as TR
ROOT = '/Users/seanjohnson/Desktop/ReEngrave'
W = ROOT + '/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt'
SIZES = [16, 20, 24, 32]
def main(out):
    from tools.omr.yolo_detector import YoloDetector
    from tools.omr.staged import cell_map
    pdf = glob.glob(ROOT + '/library/editions/*/*/*imslp984073.pdf')[0]
    prep = {p: cell_map.load_prepared(pdf, [p], dpi=600, root=cell_map.ROOT_DEFAULT)[0] for p in (2, 3)}
    det = YoloDetector(W, device='cpu')
    want = []   # (page, bar dict)
    seen = set()
    for page in (2, 3):
        for b in TR.load(page):
            if any(c['narrow'] for c in b['chords']):
                key = (page, b['system'], b['staff'], b['cell'])
                if key not in seen: seen.add(key); want.append((page, b, 'chord'))
    # never side candidates: complete-pitch bars, no '+' chord token anywhere, single heads
    rng = random.Random(506)
    cand = []
    for page in (2, 3):
        for b in TR.load(page):
            ev = b['raw']
            if not b['complete'] or not isinstance(ev, str) or '+' in ev: continue
            key = (page, b['system'], b['staff'], b['cell'])
            cand.append((page, b, 'single'))
    rng.shuffle(cand)
    # keep up to 90 cells of candidates (enough for 40+40 after filtering); chord cells first
    extra = [c for c in cand if (c[0], c[1]['system'], c[1]['staff'], c[1]['cell']) not in seen][:110]
    res = {}; t0 = time.time()
    for n, (page, b, kind) in enumerate(want + extra):
        pws, cells = prep[page]
        first = min(x.staff_index for x in cells if x.system_index == b['system'])
        cl = [x for x in cells if x.system_index == b['system'] and x.staff_index == first + b['staff'] and x.measure_index == b['cell']]
        key = (page, b['system'], b['staff'], b['cell'])
        if not cl or key in res: continue
        cell = cl[0]; ys = list(cell.staff_line_ys_canonical); sp = (ys[4] - ys[0]) / 4
        arms = {}
        ds = det.detect(cell, conf_threshold=0.25)
        arms['C16'] = [((d.x_canonical, d.y_canonical, d.x_canonical + d.width_canonical, d.y_canonical + d.height_canonical), d.smufl_name, float(d.confidence)) for d in ds]
        for s in SIZES:
            v = det.detect_view(cell, s, conf_threshold=0.25)
            arms['V%d' % s] = None if v is None else [((d.x_canonical, d.y_canonical, d.x_canonical + d.width_canonical, d.y_canonical + d.height_canonical), d.smufl_name, float(d.confidence)) for d in v[0]]
        res[key] = dict(sp=sp, ys=ys, arms=arms, shape=cell.image.shape, kind=kind, bar=b['bar'])
        if n % 10 == 0:
            print(n, len(want) + len(extra), round(time.time() - t0), flush=True)
            pickle.dump(res, open(out, 'wb'))
    pickle.dump(res, open(out, 'wb')); print('done', len(res), round(time.time() - t0))
main(sys.argv[1])
