"""2.503 step 1 -- run the ink finder over every cell of the named pages, cut EXACTLY as the staged pipeline cuts them
(`tools.omr.staged.pipeline.prepare_pages`, dpi 600), and write one small JSON of per-cell counts.  One page at a time, one process.

    python3 benchmarks/stacked-hollow-labels-2026-12/scan_pages.py OUT.json tag:imslp_id:p,p,p [tag:imslp_id:p-q ...]
Page numbers are 0-based pdf page indices (the staged pipeline's own).
"""
import sys, json, glob, time, os
sys.path.insert(0, os.path.dirname(__file__))
import finder_cell as FC
from tools.omr.staged.pipeline import prepare_pages

LIB = '/Users/seanjohnson/Desktop/ReEngrave/library/editions'

def pdf_of(imslp_id):
    g = glob.glob(f'{LIB}/*/*/*imslp{imslp_id}.pdf')
    assert len(g) == 1, (imslp_id, g)
    return g[0]

def pages_of(spec):
    out = []
    for part in spec.split(','):
        if '-' in part:
            a, b = part.split('-'); out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out

def main():
    out_path = sys.argv[1]
    res = json.load(open(out_path)) if os.path.exists(out_path) else {}
    only = json.load(open(os.environ['SCAN_ONLY'])) if os.environ.get('SCAN_ONLY') else None   # re-evaluate only cells an earlier scan flagged (stack>0 or second>0)
    for plan in sys.argv[2:]:
        tag, imslp_id, spec = plan.split(':')
        pdf = pdf_of(imslp_id)
        for p in pages_of(spec):
            key = f'{tag}:{p}'
            if key in res:
                continue
            t = time.time()
            try:
                pc = prepare_pages(pdf, [p], dpi=600)
            except Exception as e:                       # a page with no staves, a bad page
                res[key] = dict(error=repr(e)); json.dump(res, open(out_path, 'w')); continue
            cells_out = []
            for pws, cells in pc:
                for c in cells:
                    if only is not None and not any((q['s'], q['st'], q['m']) == (c.system_index, c.staff_index, c.measure_index) and (q['stack'] or q['second']) for q in only.get(key, {}).get('cells', [])):
                        continue
                    try:
                        r = FC.find_cell(c)
                    except Exception as e:
                        continue
                    ns = sum(1 for q in r['pairs'] if q[0] == 'stack'); nd = sum(1 for q in r['pairs'] if q[0] == 'second')
                    cells_out.append(dict(s=c.system_index, st=c.staff_index, m=c.measure_index, w=c.width, h=c.height, heads=len(r['heads']), stack=ns, second=nd))
            res[key] = dict(pdf=pdf, n_cells=len(cells_out), cells=cells_out, secs=round(time.time() - t, 1))
            json.dump(res, open(out_path, 'w'))
            tot = sum(c['stack'] for c in cells_out)
            print(key, 'cells', len(cells_out), 'stack pairs', tot, 'cells with stack', sum(1 for c in cells_out if c['stack']), 'secs', round(time.time() - t, 1), flush=True)
            del pc
if __name__ == '__main__':
    main()
