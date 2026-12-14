"""Sean's answered bars (data/hand-truth/bars, branch claude/bar-truth-2448-e2cf67, read only): the narrow hollow chords he says are printed.
A truth chord = two or more pitches on one onset with printed value half or whole; narrow = adjacent members at most a fourth apart."""
import json, re
TR = '/private/tmp/claude-501/s/939606582134/scratchpad/w/truth/imslp984073_%d.json'   # git show origin/claude/bar-truth-2448-e2cf67:data/hand-truth/bars/imslp984073/N.json
LET = {'C': 0, 'D': 1, 'E': 2, 'F': 3, 'G': 4, 'A': 5, 'B': 6}
def dia(p):
    m = re.match(r'([A-G])([#bn]*)(-?\d+)', p)
    return int(m.group(3)) * 7 + LET[m.group(1)]
def load(page):
    d = json.load(open(TR % page)); out = []
    for b in d['bars']:
        ev = b['events']
        if not isinstance(ev, str) or ev in ('R',):
            out.append(dict(page=page, system=b['place']['system'], staff=b['place']['staff'], cell=b['place']['cell'], bar=b['place']['bar'], name=b['place']['staff_name'], box=b['place']['cell_box_page_px'], chords=[], raw=ev, complete=('pitch' in (b.get('kinds_complete') or []))))
            continue
        chords = []
        for tok in ev.split():
            m = re.match(r'(.+?)/(\d+)(\.?)(\*\d+)?[~*^]*$', tok)
            if not m or m.group(1).startswith('r'): continue
            pit = [x for x in m.group(1).split('+') if re.match(r'[A-G][#bn]*-?\d+$', x)]
            val = int(m.group(2))
            if len(pit) >= 2 and val <= 2:
                ds = sorted(dia(x) for x in pit)
                gaps = [ds[i + 1] - ds[i] for i in range(len(ds) - 1)]
                chords.append(dict(pitches=pit, val=val, gaps=gaps, narrow=any(1 <= g <= 3 for g in gaps), unison=any(g == 0 for g in gaps)))
        out.append(dict(page=page, system=b['place']['system'], staff=b['place']['staff'], cell=b['place']['cell'], bar=b['place']['bar'], name=b['place']['staff_name'], box=b['place']['cell_box_page_px'], chords=chords, raw=ev, complete=('pitch' in (b.get('kinds_complete') or []))))
    return out
if __name__ == '__main__':
    import collections
    for p in (2, 3):
        L = load(p); print(p, 'bars', len(L), 'complete-pitch bars', sum(b['complete'] for b in L))
        c = collections.Counter(); 
        for b in L:
            for ch in b['chords']: c[('narrow' if ch['narrow'] else 'wide', 'half' if ch['val'] == 2 else 'whole')] += 1
        print(c)
