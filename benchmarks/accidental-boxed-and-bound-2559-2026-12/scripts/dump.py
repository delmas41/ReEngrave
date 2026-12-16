"""Step 0 dump (no repo change): for each accidental-only root on Sean's pages, what the saved page record holds at that note."""
import json, sys, re, collections, cv2
rec_path, bt_paths, img_tpl, outdir = sys.argv[1], sys.argv[2].split(','), sys.argv[3], sys.argv[4]
d = json.load(open(rec_path)); r = d['record']
obs_by = collections.defaultdict(list); ver_by = collections.defaultdict(list)
for o in r['observations']: obs_by[o['subject']].append(o)
for v in r['verdicts']: ver_by[v['subject']].append(v)
claims = collections.defaultdict(list)
for o in r['observations']:
    if o['quantity'] == 'claimed_area':
        pg = o['subject'].split('/')[1]
        claims[pg].append(o)
LET = 'CDEFGAB'
def pkey(p):
    m = re.match(r'([A-G])([#b]*)(-?\d)', p); return m.group(1) + m.group(3) if m else None
def gbox(sub):
    for o in obs_by[sub]:
        if o['quantity'] == 'glyph_box': return o
def V(sub, q):
    for v in ver_by[sub]:
        if v['quantity'] == q: return v
def area_of(o):
    v = o['value']
    if isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v) and o['detail'].get('unit') != 'page_ink' or o['detail'].get('area'):
        return o['detail'].get('area') or v
    return o['detail'].get('area')
for bt in bt_paths:
    items = json.load(open(bt))['items']
    for it in items:
        if it.get('loss') != 'note: accidental only' or it['kind'] != 'pitch' or it.get('hangs_on'):
            continue
        pg, sy, sf, ce = it['page'], it['system'], it['staff'], it['cell']
        cell = 'cell/%d/%d/%d/%d' % (pg, sy, sf, ce)
        sp = None
        for o in obs_by[cell]:
            if o['quantity'] == 'cell_ink_pieces': sp = o['detail'].get('staff_space_page_px')
        sp = sp or 15.75
        pre = 'glyph/%d/%d/%d/%d/' % (pg, sy, sf, ce)
        subs = sorted({s for s in list(obs_by) if s.startswith(pre)}, key=lambda s: int(s.split('/')[-1]))
        heads = []
        for s in subs:
            g = gbox(s)
            p = V(s, 'pitch'); nn = V(s, 'notehead_is_not_a_notehead')
            if g and g['value'][0].startswith('notehead') and p and p['value'] and pkey(p['value']) == pkey(it['truth']) and nn and nn['value'] is False:
                heads.append((g['detail']['bbox_page_px'][0], s, g, p))
        heads.sort()
        print('=' * 100)
        print('%s p%d | %s | truth %s got %s | %s %s | sp %.2f' % (it['where'], pg, it['sub'], it['truth'], it['got'], it['seen'], it['flag'], sp))
        if not heads:
            print('  NO matching head in cell'); continue
        x0h, hs, hg, hp = heads[0]
        hb = hg['detail']['bbox_page_px']
        acc = V(hs, 'accidental')
        print('  head %s %s conf %.2f box %s pitch %s acc %s/%s' % (hs, hg['value'][0], hg['score'], [round(x) for x in hb], hp['value'], acc and acc['value'], acc and acc['reason']))
        # accidental rows anywhere in this cell and the cell before
        for s in subs + sorted({s for s in obs_by if s.startswith('glyph/%d/%d/%d/%d/' % (pg, sy, sf, ce - 1))}):
            g = gbox(s)
            asp = [o for o in obs_by[s] if o['quantity'] == 'accidental_staff_position']
            if (g and re.match(r'(accidental|key)', g['value'][0])) or asp:
                bb = g['detail']['bbox_page_px'] if g else None
                own = V(s, 'accidental_owner'); nota = V(s, 'accidental_is_not_an_accidental')
                det = asp[0]['detail'] if asp else {}
                if bb is None and asp:
                    # own-ink: find its claim
                    bb = None
                print('  ACC %s %s conf %s box %s dx_sp %s | owner %s %s %s margin %s | not_acc %s | fam %s' % (
                    s, g['value'][0] if g else 'OWN-INK', round(g['score'], 2) if g else None, [round(x) for x in bb] if bb else None,
                    round((hb[0] - bb[2]) / sp, 2) if bb else None,
                    own and own['outcome'], own and own['value'], own and own['reason'], own and own.get('margin'),
                    nota and (nota['value'], nota['reason']), (det.get('family') or {}).get('type')))
        # claims over the place left of the head
        wx0, wx1, wy0, wy1 = hb[0] - 3.0 * sp, hb[0] + 0.3 * sp, (hb[1] + hb[3]) / 2 - 1.6 * sp, (hb[1] + hb[3]) / 2 + 1.6 * sp
        for o in claims[str(pg)]:
            a = o['detail'].get('area') or (o['value'] if isinstance(o['value'], list) and len(o['value']) == 4 and isinstance(o['value'][0], float) else None)
            if not a: continue
            if a[2] < wx0 or a[0] > wx1 or a[3] < wy0 or a[1] > wy1: continue
            print('  CLAIM %s by %s/%s kind %s area %s' % (o['id'], o['detail'].get('owner'), o['detail'].get('source'), o['detail'].get('kind') or o['detail'].get('cls'), [round(x) for x in a]))
        # other heads/glyph boxes in the window (any class)
        for s in subs:
            g = gbox(s)
            if not g or s == hs: continue
            bb = g['detail']['bbox_page_px']
            if bb[2] < wx0 or bb[0] > wx1 or bb[3] < wy0 or bb[1] > wy1: continue
            nn = V(s, 'notehead_is_not_a_notehead')
            print('  BOX %s %s conf %.2f box %s nn=%s' % (s, g['value'][0], g['score'], [round(x) for x in bb], nn and (nn['value'], nn['reason'])))
        im = cv2.imread(img_tpl % pg)
        X0, X1, Y0, Y1 = int(hb[0] - 5 * sp), int(hb[2] + 2 * sp), int((hb[1] + hb[3]) / 2 - 4 * sp), int((hb[1] + hb[3]) / 2 + 4 * sp)
        c = cv2.resize(im[Y0:Y1, X0:X1], None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
        name = '%s/%s.png' % (outdir, re.sub(r'\W+', '_', '%s_p%d_%s' % (it['where'], pg, it['sub'])))
        cv2.imwrite(name, c); print('  crop', name)
