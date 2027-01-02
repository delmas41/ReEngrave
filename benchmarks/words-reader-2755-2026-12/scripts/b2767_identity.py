"""Switch unset: every saved accidental row's family reading from this tree equals origin/main's own `_family_row_on` on the same strokes."""
import pickle, sys, os, subprocess, json, re
sys.path.insert(0, os.getcwd())
os.environ.pop('OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT', None)
from tools.omr.staged import gather as G
main_src = subprocess.check_output(['git', 'show', 'origin/main:tools/omr/staged/gather.py'], text=True)
src = main_src[main_src.index('def _family_row_on('):main_src.index('def _cell_lines_at(')]
main_af = type(sys)('tools.omr.staged.main_af'); main_af.__package__ = 'tools.omr.staged'; sys.modules[main_af.__name__] = main_af
exec(subprocess.check_output(['git', 'show', 'origin/main:tools/omr/staged/accidental_family.py'], text=True), main_af.__dict__)
ns = dict(G.__dict__, _acc_family=main_af)
exec('from __future__ import annotations\n' + src, ns)
W = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/'
for n in 'lit03 lit45 lit69 bra01 bra35 bra78 bra1314 bra1819 bra2425'.split():
    rows = [o for o in pickle.load(open(W + n + '.cells.pkl', 'rb')) if 'fam' in o]
    bad = 0
    for o in rows:
        a = G._family_row_on(o['res'], o['cls'], o['box'], set(o['blocked']), o['rivals'], o['sp'], None)
        b = ns['_family_row_on'](o['res'], o['cls'], o['box'], set(o['blocked']), o['rivals'], o['sp'])
        bad += json.dumps(a, sort_keys=True, default=str) != json.dumps(b, sort_keys=True, default=str)
    print(n, len(rows), 'differ', bad, flush=True)
