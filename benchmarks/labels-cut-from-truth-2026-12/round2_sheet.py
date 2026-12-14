"""2.510 round 2 sheets: the round-2 LABEL box (Sean's size, centre = truth step, x = ink column), red, exact size, one staff a tile.
Sheet A: the same seeded 20 stacked uppers as round 1 + 10 new uppers.  Sheet B: 16 heads the ink check HELD (seeded), to judge the check.
    python3 round2_sheet.py ROWS2_PKL OUT
"""
import sys, pickle, random, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sheet as SH, cut_truth as CT


def lbox(r):
    L = r['lab']; k = CT.kind_of(r['h']); w, h = CT.HIS_SIZE[(r['plate'], k)]
    sp = r['spl']
    return [int(round(L['cx'] - w * sp / 2)), int(round(L['cy'] - h * sp / 2)), int(round(L['cx'] + w * sp / 2)), int(round(L['cy'] + h * sp / 2))]


if __name__ == '__main__':
    rows = pickle.load(open(sys.argv[1], 'rb')); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
    for r in rows:
        r['cat'] = CT.category(r); r['ok'] = bool(r.get('cut') and r['cut'].get('ok') and not r['why'])
    old20 = [r for c, r in SH.seeded(rows) if c == 'stack-upper-hollow']
    ids = set(id(r) for r in old20)
    rnd = random.Random(25102)
    pool = sorted([r for r in rows if r['cat'] == 'stack-upper-hollow' and r['lab']['ok'] and id(r) not in ids],
                  key=lambda r: (r['plate'], r['page'], r['key'], r['h']['t'], r['h']['name']))
    new10 = rnd.sample(pool, min(10, len(pool)))
    held = sorted([r for r in rows if r['lab']['ok'] and r['lab'].get('ink_flag')], key=lambda r: (r['plate'], r['page'], r['key'], r['h']['t'], r['h']['name']))
    held16 = rnd.sample(held, min(16, len(held)))
    rgbs = {}

    def rgb(r):
        k = (r['plate'], r['page'])
        if k not in rgbs:
            rgbs[k] = CT.raster(*k)[1]
        return rgbs[k]
    key = []
    for name, sel in (('A', old20 + new10), ('B', held16)):
        tl = []
        for i, r in enumerate(sel, 1):
            n = '%s%d' % (name, i)
            if not r['lab']['ok']:
                key.append('%s\t%s p%d %s bar %s %s\tREFUSED %s' % (n, r['plate'], r['page'], r['staff_name'], r['bar'], r['h']['name'], r['lab']['why']))
                continue
            tl.append(SH.tile(rgb(r), r, lbox(r), n))
            key.append('%s\t%s p%d %s bar %s beat %g %s\t%s\t%s' % (n, r['plate'], r['page'], r['staff_name'], r['bar'], r['h']['t'], r['h']['name'],
                       'old20' if (name == 'A' and i <= 20) else ('new10' if name == 'A' else 'held'), ','.join(r['lab']['flags'])))
        SH.compose(tl, OUT / ('round2_sheet%s.png' % name), cols=5)
    (OUT / 'round2_key.tsv').write_text('\n'.join(key) + '\n')
