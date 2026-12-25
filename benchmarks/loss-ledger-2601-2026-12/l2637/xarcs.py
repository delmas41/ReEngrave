"""Every tie and slur a written file holds, by the glyphs of its two notes. arcs(xml) -> list of dict(kind, start, stop, blue, seen, start_pitch, stop_pitch,
start_onset (quarters in its measure, its voice), stop_onset). A tie: a note with <tied type=start> to the next note of its voice at the same pitch with <tied type=stop>
(carried across measures). A slur: <slur type=start number=n> to the next <slur type=stop number=n> in the part."""
import xml.etree.ElementTree as ET
ALT = {None: '', '0': '', '-1': 'b', '1': '#', '-2': 'bb', '2': 'x'}
def pitch(n):
    p = n.find('pitch')
    if p is None:
        return None
    a = p.find('alter')
    return p.findtext('step') + ALT.get(a.text if a is not None else None, '?') + p.findtext('octave')
def arcs(xml):
    root = ET.fromstring(xml)
    out = []
    for part in root.findall('part'):
        open_ties = {}   # (voice, pitch) -> rec
        open_slurs = {}  # number -> rec
        evn = {}  # voice -> running count of note events (a chord counts once)
        for m in part.findall('measure'):
            div = None
            a = m.find('attributes/divisions')
            t = {}  # voice -> onset (divisions)
            last_onset = {}
            pos = 0
            for el in m:
                if el.tag == 'attributes':
                    d = el.find('divisions')
                    if d is not None:
                        div = int(d.text); arcs.div = div
                if el.tag == 'backup':
                    pos -= int(el.findtext('duration') or 0)
                if el.tag == 'forward':
                    pos += int(el.findtext('duration') or 0)
                if el.tag != 'note':
                    continue
                dv = div or getattr(arcs, 'div', 1)
                chord = el.find('chord') is not None
                dur = int(el.findtext('duration') or 0)
                if chord:
                    onset = last_onset.get('c', pos)
                else:
                    onset = pos
                    last_onset['c'] = pos
                    if el.find('grace') is None:
                        pos += dur
                v = el.findtext('voice') or '1'
                if not chord and el.find('rest') is None:
                    evn[v] = evn.get(v, 0) + 1
                ix = evn.get(v, 0)
                rg = el.get('rg'); P = pitch(el)
                blue = el.get('color') is not None
                on_q = round(onset / dv, 4)
                for tn in el.findall('notations/tied'):
                    ty = tn.get('type')
                    if ty == 'stop' and (v, P) in open_ties:
                        r = open_ties.pop((v, P)); r.update(stop=rg, stop_pitch=P, stop_onset=on_q, stop_measure=m.get('number'), stop_blue=blue, between=ix - r['ix'] - 1)
                        out.append(r)
                for tn in el.findall('notations/tied'):
                    if tn.get('type') == 'start':
                        open_ties[(v, P)] = dict(kind='tie', part=part.get('id'), start=rg, start_pitch=P, start_onset=on_q, start_measure=m.get('number'),
                                                 arc_color=tn.get('color'), start_blue=blue, ix=ix)
                for sl in el.findall('notations/slur'):
                    ty, nb = sl.get('type'), sl.get('number') or '1'
                    if ty == 'stop' and nb in open_slurs:
                        r = open_slurs.pop(nb); r.update(stop=rg, stop_pitch=P, stop_onset=on_q, stop_measure=m.get('number'), stop_blue=blue, between=ix - r['ix'] - 1 if r.get('voice') == v else None)
                        out.append(r)
                for sl in el.findall('notations/slur'):
                    ty, nb = sl.get('type'), sl.get('number') or '1'
                    if ty == 'start':
                        open_slurs[nb] = dict(kind='slur', part=part.get('id'), start=rg, start_pitch=P, start_onset=on_q, start_measure=m.get('number'),
                                              arc_color=sl.get('color'), line_type=sl.get('line-type'), start_blue=blue, ix=ix, voice=v)
    return out
if __name__ == '__main__':
    import sys, collections
    a = arcs(open(sys.argv[1]).read())
    print(len(a), collections.Counter((x['kind'], x['arc_color'], x.get('line_type')) for x in a))
    print(a[:3])
