"""2.524 step 1: every first loss on Sean's three pages -> its ink -> who claimed it (i)-(iv). Read-only."""
import json, pickle, sys, re, collections
import xml.etree.ElementTree as ET
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/2524')
from idx import index
SC = '/private/tmp/claude-501/s/939606582134/scratchpad/'
UNIT = {'litolff': 15.75, 'brahms': 32.0}
XML = {'litolff': SC + 'fresh/litolff/litolff.fresh.musicxml', 'brahms': SC + 'fresh/brahms/brahms.fresh.musicxml'}
SCORE = {'litolff': SC + '2524/lit_score.json', 'brahms': SC + '2524/bra_score.json'}
STEPS = 'CDEFGAB'
BOTTOM = {'treble': 7*4+2, 'bass': 7*2+4, 'alto': 7*3+3, 'tenor': 7*3+1}
def gbox(I, rg):
    for o in I['objs']:
        if o['subj'] == rg and o['src'] == 'detector': return o['box']
def written_x(plate):
    """(page,sys,staff,cell) -> [(t, x, y, rg)] from the traced export."""
    out = collections.defaultdict(list)
    root = ET.parse(XML[plate]).getroot()
    gb = {}
    for part in root.findall('part'):
        div = None
        for m in part.findall('measure'):
            d_ = m.find('attributes/divisions')
            if d_ is not None: div = int(d_.text)
            cur = 0; last = 0
            for el in m:
                if el.tag == 'backup': cur -= int(el.findtext('duration')); continue
                if el.tag == 'forward': cur += int(el.findtext('duration')); continue
                if el.tag != 'note': continue
                dur = int(el.findtext('duration') or 0)
                if el.find('chord') is not None: on = last
                else: on = cur; last = cur; cur += dur
                rg = el.get('rg')
                if rg and rg.startswith('glyph/') and div:
                    s = rg.split('/'); key = tuple(int(v) for v in s[1:5])
                    out[key].append((on / div, rg))
    return out
def clef_of(plate, I, page, sysi, staff):
    # from the record's staff clef verdict, else treble
    return None
def kind_of(it):
    L = it['loss']; k = it['kind']
    if k.startswith('mark:'):
        m = k[5:]
        return {'hairpin': 'hairpin', 'dynamic': 'dynamic letter', 'word': 'word', 'staccato': 'articulation', 'fermata': 'articulation',
                'trill': 'other', 'grace': 'head (grace)', 'clef': 'other', 'rehearsal': 'other'}.get(m, 'other')
    if k == 'slur': return 'slur'
    if k == 'tie': return 'tie'
    if k == 'slash': return 'tremolo slash'
    if k == 'extra': return 'extra (written, none printed)'
    if L in ('note: accidental only',): return 'accidental'
    if k == 'rest': return 'rest'
    if k == 'value':
        try:
            tq, gq = float(it['truth']), float(it.get('wq') or it['got'] or 0)
        except Exception: return 'flag/beam (value)'
        if gq and abs(tq / gq - 1.5) < 0.01 or gq and abs(gq / tq - 1.5) < 0.01: return 'dot'
        return 'flag/beam (value)'
    return 'head'
def main():
    rows = []
    for plate in ('litolff', 'brahms'):
        d = json.load(open(SCORE[plate])); its = d['items']
        wx = written_x(plate)
        for it in its:
            if it['verdict'] == 'right' or it.get('hangs_on'): continue
            pg = it['page']; I = index(plate, pg)
            key = (pg, it['system'], it['staff'], it['cell'])
            cb = I['cells'].get(key[1:])
            lines = I['staves'].get(key[1:3])
            w = [(t, gbox(I, rg), rg) for t, rg in wx.get(key, [])]
            w = [(t, b, rg) for t, b, rg in w if b]
            rows.append(dict(plate=plate, page=pg, sys=it['system'], staff=it['staff'], cell=it['cell'], where=it['where'], kind=kind_of(it),
                             item_kind=it['kind'], loss=it['loss'], sub=it['sub'], truth=it['truth'], got=it['got'], t=it.get('t'), q=it.get('q'),
                             seen=it['root_seen'], cell_box=cb, lines=lines, written=[(t, b) for t, b, rg in w]))
    pickle.dump(rows, open(SC + '2524/fl_rows.pkl', 'wb'))
    print(len(rows), collections.Counter((r['plate'], r['kind']) for r in rows))
if __name__ == '__main__':
    main()
