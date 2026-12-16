"""2.574 micro test: the production detector at floor 0.05 on EVERY bar picture of the named pages, cut as the pipeline cuts them (2.571's
cells.build: record cell box, canonical upscale, staff lines erased; 2.571 proved the cut on 102 of 103 pictures). Production weights,
read only; serial; no OCR. Keeps every notehead-class box (page px, score).   python3 det_all.py -> SCR/l2574/det_<plate>_<page>.json"""
import json, sys, types, collections
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2574/b2573')
sys.path.insert(0, '.'); sys.path.insert(0, '../..')
import c2571 as C, cells as K
import other_publishers as OP
S = '/private/tmp/claude-501/s/939606582134/scratchpad/l2574/'
FLOOR = 0.05
def run(plate, P, pages):
    for pg in pages:
        out = []
        cks = sorted(k for k in P.cellbox if int(k.split('/')[1]) == pg)
        for ck in cks:
            if 'staff/%d/%d/%d' % tuple(int(v) for v in ck.split('/')[1:4]) not in P.lines: continue
            try:
                c = K.build(plate, P, ck)
            except Exception as e:  # noqa: BLE001
                print('skip', ck, e, flush=True); continue
            for d in K.detect(c, FLOOR):
                if str(d.smufl_name).startswith('notehead'):
                    out.append(dict(cell=ck, cls=d.smufl_name, conf=round(float(d.confidence), 3),
                                    box=[round(v, 1) for v in K.to_page(c, (d.x_canonical, d.y_canonical, d.width_canonical, d.height_canonical))]))
        json.dump(out, open(S + 'det_%s_%d.json' % (plate, pg), 'w'))
        print(plate, pg, 'cells', len(cks), 'head boxes', len(out), flush=True)
for plate, pages in (('litolff', (2, 3)), ('brahms', (1,))):
    run(plate, C.Plate(plate), pages)
for name, pages in (('mozart', (18, 20)), ('tchaikovsky', (141, 143))):
    obs, _ = OP.extract(name, set(pages))
    P = types.SimpleNamespace(lines={o['subject']: [float(v) for v in o['value']] for o in obs['staff_lines']},
                              cellbox={o['subject']: [float(v) for v in o['value']] for o in obs['cell_box']})
    C.PDF[name] = str(OP.PDF[name])
    run(name, P, pages)
