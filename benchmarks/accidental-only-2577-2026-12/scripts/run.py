import json, sys, statistics as st
sys.path.insert(0, '.')
from gap import prep, measure
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
PAGES = {'lit2': ('l577/x_lit_p2.json', '2559/litolff_p2_bin.png'), 'lit3': ('l577/x_lit_p3.json', '2559/litolff_p3_bin.png'),
         'bra1': ('l577/x_bra_p1.json', '2559/brahms_p1_bin.png')}
LOST = {  # name: (page, head sub, group)
 'Oboes21': ('lit2', 'glyph/2/0/1/4/6', 'never'), 'Clar18': ('lit2', 'glyph/2/0/2/1/3', 'never'), 'VlnII21': ('lit2', 'glyph/2/0/8/4/2', 'never'),
 'Clar56': ('lit3', 'glyph/3/0/2/7/2', 'never'), 'VlnI50': ('lit3', 'glyph/3/0/7/1/1', 'never'), 'VlnII49': ('lit3', 'glyph/3/0/8/0/3', 'never'),
 'Vla52': ('lit3', 'glyph/3/0/9/3/10', 'never'), 'Vla54': ('lit3', 'glyph/3/0/9/5/3', 'never'), 'Vla55': ('lit3', 'PSEUDO', 'never'),
 'Vla56': ('lit3', 'glyph/3/0/9/7/4', 'never'), 'Bsn77': ('lit3', 'glyph/3/1/2/12/3', 'never'), 'BraVln9': ('bra1', 'glyph/1/0/10/1/5', 'never'),
 'Clar21': ('lit2', 'glyph/2/0/2/4/1', 'wrong'), 'Bsn56': ('lit3', 'glyph/3/0/3/7/1', 'wrong'), 'Vla77': ('lit3', 'glyph/3/1/6/12/1', 'wrong'),
 'BraCello9': ('bra1', 'glyph/1/0/12/1/5', 'wrong')}
out = {'lost': {}, 'right': []}
for pg, (xj, bp) in PAGES.items():
    d = json.load(open(S + xj)); H = d['heads']; byid = {h['sub']: h for h in H}
    sp0 = H[0]['sp']; nl = None
    # one line-removal per page at the page's typical space
    import cv2
    nl = prep(S + bp, sp0)
    for nm, (p, sub, grp) in LOST.items():
        if p != pg: continue
        if sub == 'PSEUDO':
            ref = byid['glyph/3/0/9/6/5']; box = [1540.8, 1846, 1565.5, 1865]; h = dict(ref, bbox=box)
        else: h = byid[sub]
        m = measure(nl, h['bbox'], h['sp'], h['barline_x1']); m['group'] = grp; m['written'] = h['written']; m['sp'] = h['sp']
        out['lost'][nm] = m
    for h in H:
        if h['acc_reason'] != 'printed_glyph' or not h['truth'] or any(t[1] != 'right' for t in h['truth']): continue
        if h['sub'] in [v[1] for v in LOST.values()]: continue
        m = measure(nl, h['bbox'], h['sp'], h['barline_x1']); m.update(page=pg, sub=h['sub'], acc=h['acc'], written=h['written'], sp=h['sp'], cell=h['cell']); out['right'].append(m)
json.dump(out, open(S + 'l577/gap.json', 'w'))
for k, m in out['lost'].items(): print(k, m['group'], m['written'], {a: (round(b, 2) if isinstance(b, float) else b) for a, b in m.items() if a in ('head_run_sp', 'gap_sp', 'joined_2d', 'comp_w_sp', 'touches_barline')}, m['sign'] and {a: round(b, 2) for a, b in m['sign'].items()})
print(len(out['right']), 'right')
