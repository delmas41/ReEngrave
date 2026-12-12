"""Per part: number of measures and every clef (measure index 0-based, measure number, staff number, clef, position-in-measure in divisions)."""
import sys, zipfile, xml.etree.ElementTree as ET, json

def load(p):
    if p.endswith('.mxl'):
        z = zipfile.ZipFile(p)
        names = [n for n in z.namelist() if n.endswith('.xml') and not n.startswith('META')]
        return ET.fromstring(z.read(names[0]))
    return ET.parse(p).getroot()

def clefname(c):
    s = c.findtext('sign'); l = c.findtext('line'); oc = c.findtext('clef-octave-change')
    m = {('G','2'):'treble',('F','4'):'bass',('C','3'):'alto',('C','4'):'tenor',('C','1'):'soprano',('F','3'):'baritoneF',('C','2'):'mezzo',('percussion',None):'perc'}
    n = m.get((s,l), f'{s}{l}')
    if oc: n += f'/{oc}'
    return n

def seq(path):
    root = load(path)
    names = {sp.get('id'): (sp.findtext('part-name') or '').strip() for sp in root.iter('score-part')}
    out = {}
    for part in root.iter('part'):
        ms = part.findall('measure')
        cl = []
        for i, m in enumerate(ms):
            pos = 0
            for el in m:
                if el.tag == 'attributes':
                    for c in el.findall('clef'):
                        cl.append((i, m.get('number'), c.get('number') or '1', clefname(c), pos))
                elif el.tag in ('note',):
                    if el.find('chord') is None and el.find('duration') is not None:
                        pos += int(el.findtext('duration'))
                elif el.tag == 'backup':
                    pos -= int(el.findtext('duration'))
                elif el.tag == 'forward':
                    pos += int(el.findtext('duration'))
        out[part.get('id')] = {'name': names.get(part.get('id')), 'n': len(ms), 'clefs': cl}
    return out

if __name__ == '__main__':
    d = seq(sys.argv[1])
    for pid, v in d.items():
        print(pid, repr(v['name'][:22]), 'bars', v['n'], 'clefs', len(v['clefs']), v['clefs'][:3])
