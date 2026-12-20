import sys, glob, time, pickle, json
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a575f3812c5637000')
from tools.omr.staged import cell_map as CM
from tools.omr.staged.gather import _system_local
PDF = {'litolff': 'library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
       'brahms': glob.glob('library/editions/brahms/symphony-1-op68/*imslp317803.pdf')[0]}
out = {}
for plate, pages in (('litolff', [2, 3, 4, 6, 8, 9, 10]), ('brahms', [1, 4])):
    for p in pages:
        t = time.time()
        (pws, cells), = CM.load_prepared(PDF[plate], [p])
        local = _system_local(pws.staves)
        st = {}
        for i, s in enumerate(pws.staves):
            ys = getattr(s, 'line_ys', None) or getattr(s, 'lines', None)
            st[i] = dict(top=float(s.top) if hasattr(s, 'top') else None, bottom=float(s.bottom) if hasattr(s, 'bottom') else None,
                         spacing=float(getattr(s, 'spacing', 0) or 0), x0=float(getattr(s, 'x_start', 0) or 0), x1=float(getattr(s, 'x_end', 0) or 0),
                         sys_staff=local.get(i))
        cl = {}
        for c in cells:
            si = int(c.staff_index); ss = local.get(si)
            if ss is None: continue
            cl[(ss[0], ss[1], int(c.measure_index))] = [float(v) for v in (getattr(c, 'bbox_page_px', None) or [])]
        out[(plate, p)] = dict(staves=st, cells=cl, shape=pws.page.binary.shape if hasattr(pws.page, 'binary') else None)
        print(plate, p, round(time.time() - t, 1), len(cl), out[(plate, p)]['shape'], flush=True)
pickle.dump(out, open('/private/tmp/claude-501/s/939606582134/scratchpad/r2602/geo.pkl', 'wb'))
