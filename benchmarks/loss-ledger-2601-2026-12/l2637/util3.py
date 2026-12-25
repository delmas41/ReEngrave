import xml.etree.ElementTree as ET
ALT = {None: '', '0': '', '-1': 'b', '1': '#', '-2': 'bb', '2': 'x'}


def notes_of(xml):
    out = {}
    root = ET.fromstring(xml); div = 1
    for part in root.findall('part'):
        ev = {}
        for m in part.findall('measure'):
            pos = 0; last = 0
            for el in m:
                if el.tag == 'attributes' and el.find('divisions') is not None:
                    div = int(el.findtext('divisions'))
                if el.tag == 'backup':
                    pos -= int(el.findtext('duration') or 0)
                if el.tag == 'forward':
                    pos += int(el.findtext('duration') or 0)
                if el.tag != 'note':
                    continue
                ch = el.find('chord') is not None; vo = el.findtext('voice') or '1'
                if not ch:
                    ev[vo] = ev.get(vo, 0) + 1
                on = last if ch else pos
                if not ch:
                    last = pos
                    if el.find('grace') is None:
                        pos += int(el.findtext('duration') or 0)
                p = el.find('pitch')
                if p is not None and el.get('rg'):
                    a = p.find('alter')
                    out[el.get('rg')] = dict(p=p.findtext('step') + ALT.get(a.text if a is not None else None, '?') + p.findtext('octave'),
                                             t=round(on / div, 4), ev=(part.get('id'), vo, ev.get(vo, 0)), m=m.get('number'))
    return out


def cellk(g):
    a = g.split('/'); return (int(a[1]), int(a[2]), int(a[3]), int(a[4]))


