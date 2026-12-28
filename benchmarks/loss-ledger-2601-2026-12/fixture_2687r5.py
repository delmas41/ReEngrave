"""ROADMAP 2.687 round 5: cut a real case for tests/fixtures/note_stems_2687.json.gz from a saved page gather (rows without the lane's own note_stem_ink rows) and the
page's 600 dpi render: the rows of every glyph whose page box meets the region, their cells' rows, the staves', and the page strokes / claims
that meet it; the ink crop packed.  usage: cut_case.py RECORD PDF PAGE x0,y0,x1,y1 NAME WHY HIS_JSON OUT_JSON"""
import sys, json, gzip, base64, pathlib
import numpy as np
from tools.omr.staged.record import Q, READERS
from tools.omr.staged import note_stems as NS
from tools.omr import preprocessing as PP
recp, pdf, page, reg, name, why, his, out = sys.argv[1:9]
page = int(page); x0, y0, x1, y1 = [int(v) for v in reg.split(',')]
raw = pathlib.Path(recp).read_bytes()
rec = json.loads(gzip.decompress(raw) if recp.endswith('.gz') else raw); rec = rec.get('record', rec)
ok, okq = READERS.all(), Q.all()
obs = [o for o in rec['observations'] if o.get('reader') != 'note_stem_ink' and o.get('reader') in ok and o['quantity'] in okq]
def meets(b):
    return b is not None and len(b) == 4 and b[0] < x1 and b[2] > x0 and b[1] < y1 and b[3] > y0
pre = 'glyph/%d/' % page
glyphs = {o['subject'] for o in obs if o['quantity'] == 'glyph_box' and o['subject'].startswith(pre) and meets((o.get('detail') or {}).get('bbox_page_px'))}
cells = {'cell/' + '/'.join(g.split('/')[1:5]) for g in glyphs}
staves = {'staff/' + '/'.join(g.split('/')[1:4]) for g in glyphs}
rows = []
for o in obs:
    s, q, d = o['subject'], o['quantity'], o.get('detail') or {}
    keep = (s in glyphs and q in ('glyph_box', 'notehead_class', 'rest', 'articulation_mark', 'notehead_staff_position')) or (s in cells and q in ('cell_box', 'cell_staff_space', 'stem')) \
        or (s in staves and q == 'staff_lines') \
        or (s == 'page/%d' % page and q == 'page_stroke' and meets(d.get('bbox_page_px'))) \
        or (s.startswith('page/%d' % page) and q == 'claimed_area' and isinstance(o.get('value'), list) and meets(o['value']))
    if keep:
        rows.append(dict(id=o['id'], subject=s, quantity=q, value=o['value'], reader=o['reader'], frame=o['frame'], detail=d))
rgb = PP.render_page(pdf, page, dpi=600).rgb
ink = NS.binarise(rgb)
crop = ink[y0:y1, x0:x1]
case = dict(why=why, focus=sorted(glyphs)[0], plate='Litolff' if 'litolff' in pdf else 'Brahms', page=page, origin=[x0, y0], shape=list(crop.shape), page_shape=list(ink.shape),
            ink=base64.b64encode(np.packbits(crop.astype(np.uint8).ravel()).tobytes()).decode(), rows=rows, his=json.loads(his))
json.dump({name: case}, open(out, 'w'))
print(name, len(rows), 'rows', len(glyphs), 'glyphs', crop.shape)
