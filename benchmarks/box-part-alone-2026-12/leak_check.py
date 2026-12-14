"""2.515: the never-train pages against this run's training list, with leakage_guard.py (2.112).
  1. KEY by page: every training source cell placed by the guard's manifest index; any on a never-train page is a leak; any the guard
     cannot place is printed (the build placed it from its version manifest).
  2. EXACT + KEY + NEAR (the guard's check_leak) against the cells STAGED hands the detector on Sean's truth pages (Brahms 317803 idx 0, 1;
     Litolff 984073 idx 2, 3; Simrock 405834 idx 4), keyed (edition, page, system, staff, measure).
    PYTHONPATH=. python3 leak_check.py SOURCES_JSON
"""
import sys, json, glob, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'omr-second-detector-2026-10'))
import leakage_guard as LG
NEVER = {('imslp317803', p) for p in (0, 1, 4, 5, 8, 12, 14, 19, 25)} | {('imslp984073', p) for p in (1, 2, 3, 4, 6, 8, 9, 10, 11, 16)} | {('imslp405834', 4)}
src = json.load(open(sys.argv[1]))
train = []
seen = set()
for img, v, stem in src['train'] + src['val']:
    if img in seen: continue
    seen.add(img)
    k = LG.key_of(stem); m = LG.manifest_index().get(stem)
    train.append(LG.Cell(f'{v}/{stem}', Path(img), k, v, m['lines'] if m else None))
on_never = [c.name for c in train if c.key and c.key[:2] in NEVER]
unplaced = [c.name for c in train if not c.key]
print('training source cells', len(train), '| on a never-train page (guard key):', len(on_never), on_never[:10], '| guard cannot place:', len(unplaced), unplaced[:10])
from tools.omr.staged import cell_map
ROOT = '/Users/seanjohnson/Desktop/ReEngrave'
test = []
for ed, pages in (('imslp317803', (0, 1)), ('imslp984073', (2, 3)), ('imslp405834', (4,))):
    pdf = glob.glob(f'{ROOT}/library/editions/*/*/*{ed}.pdf')[0]
    for p in pages:
        try:
            _, cells = cell_map.load_prepared(pdf, [p], dpi=600, root=cell_map.ROOT_DEFAULT)[0]
        except cell_map.CellMapError as e:
            print('no STAGED cell map for', ed, p, '-> page-key check only for this page'); continue
        for c in cells:
            c_ = LG.Cell(f'{ed}:{p}:{c.system_index}:{c.staff_index}:{c.measure_index}', None, (ed, p, c.system_index, c.staff_index, c.measure_index), 'test',
                         list(c.staff_line_ys_canonical))
            im = c.image
            c_._im = im if im.ndim == 3 else __import__('cv2').cvtColor(im, __import__('cv2').COLOR_GRAY2BGR)
            test.append(c_)
print('test cells (truth pages, STAGED cell map):', len(test), collections.Counter(c.key[:2] for c in test))
r = LG.check_leak(test, train)
print('leakage_guard.check_leak: exact %d, same-key %d, near %d' % (len(r['exact']), len(r['key']), len(r['near'])))
for kind in ('exact', 'key', 'near'):
    for x in r[kind][:10]: print(' ', kind, x)
print('RESULT:', 'CLEAN' if not (on_never or r['exact'] or r['key'] or r['near']) else 'LEAK')
