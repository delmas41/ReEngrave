"""2.574 population: his judged notes on Litolff pp 2-3 and Brahms p1 (2.571's pop.json from the 2.563 ledger), each placed by TWO witnesses
where it was read: the ledger's ink box and the box the pipeline WROTE for it (the record's glyph box). A read row whose ink-box centre is
not inside its written box (padded 0.3 sp) is dropped as misplaced; so is any row whose ink centre lies outside its own bar (cell box): 224 of 1,922, mostly a tied or held half note whose row points at the bar before (the ledger's column estimate landed on another note: Flutes bar 51 D6's
ink box is bar 50's half note). A lost row has only its ink box (each looked at by eye, sheets lost_a / lost_b)."""
import json, sys
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2574/b2573')
import c2571 as C
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
_P = {}
def plate(n):
    if n not in _P: _P[n] = C.Plate(n)
    return _P[n]
def rows():
    pop = json.load(open(S + '2571/pop.json'))
    out, drop = [], 0
    for r in pop:
        if r['kind'] != 'note': continue
        sp = r['ink']['px_per_space']; ib = r['ink_box']; cx, cy = (ib[0] + ib[2]) / 2, (ib[1] + ib[3]) / 2
        if r['group'] == 'read':
            wb = plate(r['plate']).by_subj.get(r['written_box'])
            if not wb: drop += 1; continue
            b = wb['box']; pad = 0.3 * sp
            if not (b[0] - pad <= cx <= b[2] + pad and b[1] - pad <= cy <= b[3] + pad): drop += 1; continue
            r = dict(r, wcls=wb['cls'], wbox=b)
        cb = plate(r['plate']).cellbox.get('cell/%d/%d/%d/%d' % (r['page'], r['system'], r['staff'], r['cell']))
        if not cb or not (cb[0] - 2 <= cx <= cb[2] + 2): drop += 1; continue   # the ledger's place is outside its own bar
        r = dict(r, cx=cx, cy=cy, sp=sp, hollow=r['value_q'] in (2.0, 3.0))
        out.append(r)
    return out, drop
