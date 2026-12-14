"""2.509 -- the learning-curve training lists.  Base = the 2.4b CONTROL mix (v1-v4 2x dense + v13-v22 distill25 form; no v24), with
(a) every cell from the truth pages (Litolff 984073 page index 2 and 3; names beet5-p3-*, beet5-p4-* in the 984073 versions) removed and
(b) every cell holding a stacked hollow pair removed.  Then the usable pair cells (step0 pairs.json, held-out pages already excluded) are
added back at three nested sizes -- one third, two thirds, all -- each repeated so every arm has the SAME number of pair entries
(PAIR_ENTRIES), so every arm runs the same number of steps.  Arm `zero` adds dense/base cells... no: `zero` adds nothing and is
padded with the same number of base hollow-campaign entries so its steps match (control: the recipe without the pairs).
A pair cell's image+label is the distill25 copy when one exists (what the production recipe trains on), else the user-labeled file.
    python3 build_arms.py PAIRS_JSON OUTROOT
"""
import sys, os, json, glob, random, hashlib, collections, yaml
MAIN = '/Users/seanjohnson/Desktop/ReEngrave'
UL = MAIN + '/data/user-labeled'; D25 = MAIN + '/data/user-labeled-distill25'
DENSE = ['v1-2026-05-18-orchestral', 'v2-2026-06-08-beet5', 'v3-2026-06-09-mahler5', 'v4-2026-06-10-la-mer']
HOLLOW = ['v13-2026-09-03-complete-v7-beet5-bolero', 'v14-2026-09-03-complete-litolff', 'v15-2026-09-03-complete-peters', 'v16-2026-09-03-complete-eulenburg',
          'v17-2026-09-03-complete-simrock', 'v18-2026-09-03-complete-breitkopf', 'v19-2026-09-03-complete-mahler1', 'v20-2026-09-03-complete-elgar1',
          'v21-2026-09-03-complete-lamer', 'v22-2026-09-04-simrock-dense']
PAIR_ENTRIES = 120
CLASSES = json.load(open(MAIN + '/tools/omr/training/deepscoresv2_208_classes.json'))


def hfrac(key): return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], 'big') / 2 ** 64
def is_val(v, stem): return hfrac(f'reengrave:{v}:{stem}') < 0.15


def manifest_pages():
    import re
    out = {}
    for v in DENSE + HOLLOW + ['v7-2026-09-02-hollow', 'v8-2026-09-02-hollow2-5pub', 'v24-2026-10-13-hollow4-train']:
        m = json.load(open(f'{UL}/{v}/metadata.json')); man = m['source']['manifest']
        d = json.load(open(MAIN + '/' + man)); cells = d if isinstance(d, list) else d.get('cells', d)
        if isinstance(cells, dict): cells = list(cells.values())
        for c in cells:
            mm = re.search(r'imslp(\d+)', os.path.basename(str(c.get('pdf', ''))).lower())
            out[(v, c['cell_id'])] = ('imslp' + mm.group(1) if mm else '?', int(c['page']))
    return out


def nc_ok(img, root):
    """the 214-class footgun: v1-v4 labels carry class ids >= 208, which ultralytics drops the WHOLE cell for.  Same fix as
    build_catalog_yaml: a copy of the label file without those lines (image symlinked) under ROOT/_nc208/<version>/."""
    lab = img.replace('/images/', '/labels/'); lab = os.path.splitext(lab)[0] + '.txt'
    lines = open(lab).read().splitlines()
    keep = [l for l in lines if l.strip() and int(l.split()[0]) < len(CLASSES)]
    if len(keep) == len([l for l in lines if l.strip()]): return img
    v = img.split('/')[-3]; d = f'{root}/_nc208/{v}'; os.makedirs(d + '/images', exist_ok=True); os.makedirs(d + '/labels', exist_ok=True)
    new = f'{d}/images/{os.path.basename(img)}'
    if not os.path.lexists(new): os.symlink(os.path.realpath(img), new)
    open(f'{d}/labels/{os.path.splitext(os.path.basename(img))[0]}.txt', 'w').write('\n'.join(keep) + '\n')
    NCFIX[0] += 1
    return new
NCFIX = [0]


def main():
    pairs = json.load(open(sys.argv[1])); root = sys.argv[2]; os.makedirs(root, exist_ok=True)
    pages = manifest_pages()
    held_page = lambda v, s: pages.get((v, s), ('?', -1)) in {('imslp984073', 2), ('imslp984073', 3)}
    usable = [p for p in pairs if not p['held']]
    pair_cells = set()       # (version, stem) of every version copy of a pair cell (to remove from base)
    for p in pairs:
        for v, c in p['versions']: pair_cells.add((v, c))
    # base lists
    train, val = [], []; removed = collections.Counter()
    for v in DENSE + HOLLOW:
        for img in sorted(glob.glob(f'{D25}/{v}/images/*')):
            stem = os.path.splitext(os.path.basename(img))[0]
            if not os.path.exists(f'{D25}/{v}/labels/{stem}.txt'): continue
            if held_page(v, stem): removed['held page'] += 1; continue
            if (v, stem) in pair_cells: removed['pair cell'] += 1; continue
            (val if is_val(v, stem) else train).append(nc_ok(img, root))
    dense = [l for l in train if any('/' + d + '/' in l for d in DENSE)]; hol = [l for l in train if l not in dense]
    base = dense * 2 + hol
    # pair cells: one image per physical cell (a cell can hold two pairs)
    cells = collections.OrderedDict()
    for p in usable:
        src = None
        for v, c in p['versions']:
            if os.path.exists(f'{D25}/{v}/labels/{c}.txt'):
                src = (glob.glob(f'{D25}/{v}/images/{c}.*')[0], v, c); break
        if src is None:
            v, c = p['versions'][0]; src = (glob.glob(f'{UL}/{v}/images/{c}.*')[0], v, c)
        src = (nc_ok(src[0], root),) + src[1:]
        cells.setdefault(src[0], dict(img=src[0], v=src[1], c=src[2], ed=p['ed'], page=p['page'], npairs=0))['npairs'] += 1
    cl = list(cells.values()); random.Random(2509).shuffle(cl)
    n = len(cl); k1 = round(n / 3); k2 = round(2 * n / 3)
    arms = {'third': cl[:k1], 'twothirds': cl[:k2], 'all': cl}
    # zero arm pad: base hollow-campaign cells (not pair cells), so its step count matches
    pad = [l for l in hol]; random.Random(9052).shuffle(pad)
    man = dict(base_train=len(base), base_dense_x2=len(dense) * 2, base_hollow=len(hol), base_val=len(val), removed=dict(removed),
               pair_cells=n, pair_entries=PAIR_ENTRIES, arms={})
    for name, sel in list(arms.items()) + [('zero', None)]:
        d = f'{root}/{name}'; os.makedirs(d, exist_ok=True)
        if sel is None:
            extra = (pad * 10)[:PAIR_ENTRIES]; info = dict(cells=0, pairs=0)
        else:
            extra = [sel[i % len(sel)]['img'] for i in range(PAIR_ENTRIES)]
            info = dict(cells=len(sel), pairs=sum(c['npairs'] for c in sel), litolff_pairs=sum(c['npairs'] for c in sel if c['ed'] in ('imslp984073', 'imslp575951')),
                        list=[(c['v'], c['c'], c['npairs']) for c in sel])
        # user-labeled images live under data/user-labeled/<v>/images -> labels resolve by /images/ -> /labels/
        open(f'{d}/train.txt', 'w').write('\n'.join(base + extra) + '\n')
        open(f'{d}/val.txt', 'w').write('\n'.join(val) + '\n')
        yaml.safe_dump(dict(path=d, train=f'{d}/train.txt', val=f'{d}/val.txt', nc=len(CLASSES), names={i: nm for i, nm in enumerate(CLASSES)}),
                       open(f'{d}/catalog.yaml', 'w'), sort_keys=False)
        info['train_lines'] = len(base) + len(extra); man['arms'][name] = info
    man['labels_filtered_nc208'] = NCFIX[0]
    json.dump(man, open(f'{root}/manifest.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in man.items() if k != 'arms'}), {k: {kk: vv for kk, vv in v.items() if kk != 'list'} for k, v in man['arms'].items()})


main()
