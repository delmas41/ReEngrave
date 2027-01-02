"""Real head-box questions from both publishers (Litolff imslp575951 p5, Breitkopf imslp317803 p19): the page crop round a far head, the
question the page asked, and THE ANSWER `origin/main` (before ROADMAP 2.768) gave on that crop. Run with PYTHONPATH on a MAIN tree, with
`page_ctx.py` (library/_manager-reads-0101/l2768/) importable: `python3 make_fixture.py`."""
import json, pathlib, sys

import numpy as np

sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2768')
from page_ctx import build, FH  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent


def plain(v):
    if isinstance(v, dict):
        return {str(k): plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    if isinstance(v, np.generic):
        return v.item()
    return v


cases, crops = {}, {}
for which in ('litolff', 'brahms'):
    ctx, far, _ = build(which)
    hollow = [h for h in far if FH.head_kind(h['cls']) == 'hollow']
    filled = [h for h in far if FH.head_kind(h['cls']) == 'filled']
    picks = hollow[:: max(1, len(hollow) // 2)][:2] + filled[:: max(1, len(filled) // 3)][:3]
    for i, h in enumerate(picks):
        name = '%s_%s_%d' % (which, FH.head_kind(h['cls']), i)
        lines = FH.frame_lines_for_head(ctx.gray, h['global_lines'], h['box'])
        sp = (max(lines) - min(lines)) / 4.0
        x0, y0, x1, y1 = h['box']
        pad = int(6 * sp)
        cx0, cy0 = max(0, int(x0) - pad), max(0, int(y0) - pad)
        cx1, cy1 = int(x1) + pad, int(y1) + pad
        crop = ctx.gray[cy0:cy1, cx0:cx1].copy()

        def move(b):
            return [float(b[0]) - cx0, float(b[1]) - cy0, float(b[2]) - cx0, float(b[3]) - cy0]

        def near(b):
            return b[2] > cx0 and b[0] < cx1 and b[3] > cy0 and b[1] < cy1
        nh = [[s, move(b)] for s, b in ctx.nh if near(b)]
        acc = [[s, move(b)] for s, b in ctx.acc if near(b)]
        q = dict(subject=h['subject'], box=move(h['box']), kind=FH.head_kind(h['cls']), lines=[float(v) - cy0 for v in lines],
                 spacing=float(sp), thickness=float(ctx.thickness), med_sp=float(ctx.med_sp), shape=plain(ctx.shape), nh=nh, acc=acc)
        page = FH.FarHeadPage(crop, [], [], {})
        page.thickness, page.med_sp = q['thickness'], q['med_sp']
        assert page.adopt(q['shape'], 'fixture')
        page.nh = [(s, tuple(b)) for s, b in nh]
        page.acc = [(s, tuple(b)) for s, b in acc]
        q['answer'] = plain(page._standard_box(dict(subject=q['subject'], box=tuple(q['box']), kind=q['kind']), q['lines'], q['spacing']))
        cases[name], crops[name] = q, crop

(HERE / 'cases.json').write_text(json.dumps(cases, indent=1))
np.savez_compressed(HERE / 'crops.npz', **crops)
print({n: (c['answer']['pass'], c['answer']['fit']) for n, c in cases.items()})
