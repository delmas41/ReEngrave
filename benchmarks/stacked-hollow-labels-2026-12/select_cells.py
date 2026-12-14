"""2.503 item 1 -- choose the cells from the finder scans (scan_final.json = the tightened finder, cells the loose scan flagged; scan_loose.json = the
first, looser scan of every cell, used only to find cells with no counter at all).  Writes selection.json (input of build_batch.py) and sites.tsv.
Rules: pages in exclusions.py never; at most CAP cells per page; highest finder count first per work; quotas per work for variety of publisher."""
import json, os, random, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import exclusions, scan_pages
exclusions.check_against_sample_file(os.path.join(HERE, '..', '..'))
F = json.load(open(os.path.join(HERE, 'scan_final.json'))); L = json.load(open(os.path.join(HERE, 'scan_loose.json')))
WORKS = {  # tag: (imslp, work, publisher, stack cells wanted, empty cells wanted)
    'lit': ('984073', 'Beethoven Symphony 5 mvt 1 (rest of the movement and the following pages)', 'Henry Litolff 1870', 18, 2),
    'brah': ('317803', 'Brahms Symphony 1 mvt 1', 'Breitkopf & Haertel (Brahms Saemtliche Werke)', 10, 1),
    'schu3': ('13086', 'Schumann Symphony 3 Op.97', 'C.F. Peters 1887', 24, 2),
    'moz40': ('984555', 'Mozart Symphony 40 K.550', "Breitkopf & Haertel (Mozart's Werke)", 12, 1),
}
CAP = 4
# Cells OUR look at the first selection's contact sheets found to hold NO stacked hollow pair (tremolo bars, beamed black heads, a clef):
# (tag, page0, system, staff, measure); None = any.  The finder's choices are never kept on its own word.
DROP = [('brah', None, 1, 17, 0), ('brah', 10, 1, 13, 3), ('brah', 16, 0, 11, 10), ('lit', 21, 0, 8, 1), ('lit', 20, 0, 3, 10),
        ('moz40', 22, 1, 17, 7), ('moz40', 22, 1, 16, 7), ('moz40', 17, 0, 10, None), ('moz40', 19, 0, 6, 4),
        ('schu3', 3, 0, 8, 0), ('schu3', 4, 1, 14, 0), ('schu3', 8, 1, 21, 0)]
def dropped(tag, pg, c):
    return any(d[0] == tag and d[1] in (None, pg) and d[2:4] == (c['s'], c['st']) and d[4] in (None, c['m']) for d in DROP)
rng = random.Random(503); sel = []
for tag, (imslp, work, pub, nst, nem) in WORKS.items():
    assert imslp not in exclusions.EXCLUDE_WORKS
    cand = []
    for k, v in F.items():
        if not k.startswith(tag + ':') or 'cells' not in v: continue
        pg = int(k.split(':')[1]); assert pg not in exclusions.EXCLUDE.get(imslp, ())
        for c in v['cells']:
            if c['stack'] and not dropped(tag, pg, c): cand.append((c['stack'], rng.random(), pg, c))
    cand.sort(key=lambda t: (-t[0], t[1]))
    per = {}; got = 0
    for n, _, pg, c in cand:
        if per.get(pg, 0) >= CAP or got >= nst: continue
        per[pg] = per.get(pg, 0) + 1; got += 1
        sel.append(dict(tag=tag, imslp=imslp, pdf=scan_pages.pdf_of(imslp), page=pg, s=c['s'], st=c['st'], m=c['m'], stratum='stack', stack=c['stack'], second=c['second'], heads=c['heads'], work=work, publisher=pub))
    empt = []
    for k, v in L.items():
        if not k.startswith(tag + ':') or 'cells' not in v: continue
        pg = int(k.split(':')[1])
        for c in v['cells']:
            if c['heads'] == 0 and c['m'] > 0: empt.append((pg, c))
    rng.shuffle(empt)
    seen = set()
    for pg, c in empt:
        if len([e for e in sel if e['tag'] == tag and e['stratum'] == 'empty']) >= nem: break
        if pg in seen: continue
        seen.add(pg)
        sel.append(dict(tag=tag, imslp=imslp, pdf=scan_pages.pdf_of(imslp), page=pg, s=c['s'], st=c['st'], m=c['m'], stratum='empty', stack=0, second=0, heads=0, work=work, publisher=pub))
json.dump(dict(cells=sel), open(os.path.join(HERE, 'selection.json'), 'w'), indent=1)
with open(os.path.join(HERE, 'sites.tsv'), 'w') as f:
    f.write('tag\tpdf_page0\tsystem\tstaff\tmeasure\tstratum\tfinder_stack_pairs\twork\n')
    for e in sel: f.write(f"{e['tag']}\t{e['page']}\t{e['s']}\t{e['st']}\t{e['m']}\t{e['stratum']}\t{e['stack']}\t{e['work']}\n")
import collections
print(collections.Counter((e['tag'], e['stratum']) for e in sel), 'finder pairs', sum(e['stack'] for e in sel), 'pages', len({(e['tag'], e['page']) for e in sel}))
