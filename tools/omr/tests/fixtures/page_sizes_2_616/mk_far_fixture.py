"""2.616 r3 fixture: real page pixels round far half-note heads of the full-size Litolff (pp 3, 7): a gray crop (page render 600 dpi, as the far-head
reader reads it), the head's detector box and the staff space in the crop, and the page's own hollow height this lane files. Cases: the heads
Probe BA pass 2 found refused 'too tall' today and right under the page's bound, and heads that must stay refused (two heads' ink)."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aebee325bd21cc5ed')
from tools.omr import preprocessing as PP
from tools.omr.staged import record_io
from tools.omr.annotate import ledger_grid as lg
S = '/private/tmp/claude-501/s/939606582134/scratchpad'
PDF = '/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf'
OUT = '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aebee325bd21cc5ed/tools/omr/tests/fixtures/page_sizes_2_616/'
my = json.load(open(S + '/l2616/my_sizes.json'))
CASES = {3: ('fs0123', ['glyph/3/0/1/2/2', 'glyph/3/0/4/8/1', 'glyph/3/0/1/5/9', 'glyph/3/1/2/4/14', 'glyph/3/0/0/2/0']),
         7: ('fs057', ['glyph/7/0/5/10/2', 'glyph/7/1/1/11/1', 'glyph/7/1/7/10/1', 'glyph/7/0/2/2/6', 'glyph/7/0/3/2/1', 'glyph/7/0/1/2/2'])}
arrays, meta = {}, []
for p, (rec, keys) in CASES.items():
    r = record_io.load_record(f'{S}/probe-AY/records/{rec}.gathered.record.json')['record']
    box, lines = {}, {}
    for o in r['observations']:
        if o['quantity'] == 'glyph_box' and o['subject'] in keys:
            box[o['subject']] = [float(v) for v in o['detail']['bbox_page_px']]
        elif o['quantity'] == 'staff_lines' and o['subject'].startswith('staff/%d/' % p):
            lines[o['subject']] = [float(v) for v in o['value']]
    del r
    pi = PP.render_page(PDF, p, 600)
    gray = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY) if pi.rgb.ndim == 3 else pi.rgb
    for k in keys:
        q = k.split('/'); L = lines['staff/%s/%s/%s' % (q[1], q[2], q[3])]
        sp = (L[4] - L[0]) / 4.0
        b = box[k]; x0 = int(max(0, b[0] - 3 * sp)); y0 = int(max(0, b[1] - 3 * sp))
        x1 = int(min(gray.shape[1], b[2] + 3 * sp)); y1 = int(min(gray.shape[0], b[3] + 3 * sp))
        crop = gray[y0:y1, x0:x1].copy()
        cb = [b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0]
        full = lg.head_ink_box(gray, b, sp)
        name = k.replace('/', '_')
        arrays[name] = crop
        meta.append(dict(name=name, key=k, page=p, box=cb, sp=sp, page_height=my['full|%d' % p]['tall_sp'],
                         whole_page_today=dict(ok=full['ok'], why=full['why'], height_sp=full['height_sp'])))
        print(k, meta[-1]['whole_page_today'])
    del gray, pi
np.savez_compressed(OUT + 'far_heads.npz', **arrays)
json.dump(meta, open(OUT + 'far_heads.json', 'w'), indent=0)
