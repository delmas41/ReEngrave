"""ROADMAP 2.757 r2: score OFF -> ON of every answered page with bar_truth and list every changed direction (dynamics and words). Deletes nothing.
usage: letters_r2_score.py [words]"""
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

W = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2757r2/'
T = os.getcwd()
PAGES = {'bra01': [1], 'bra35': [4, 5], 'bra78': [8], 'bra1314': [14], 'bra1819': [19], 'bra2425': [25],
         'lit03': [1, 2, 3], 'lit45': [5], 'lit69': [7, 8, 9]}


def directions(path):
    root = ET.parse(path).getroot()
    names = {s.get('id'): s.findtext('part-name') for s in root.find('part-list').findall('score-part')}
    out = {}
    for p in root.findall('part'):
        for m in p.findall('measure'):
            got = []
            for d in m.findall('direction'):
                for y in d.iter('dynamics'):
                    got.append(''.join(c.tag if c.tag != 'other-dynamics' else (c.text or '') for c in y) + (' (blue)' if y.get('color') else ''))
                for w in d.iter('words'):
                    got.append('words:' + (w.text or '') + (' (blue)' if w.get('color') else ''))
            out[(p.get('id'), names.get(p.get('id')), m.get('number'))] = sorted(got)
    return out


def main(words):
    env = {k: v for k, v in os.environ.items() if not k.startswith('OMR_')}
    env.update(PYTHONPATH=T, PYTHONDONTWRITEBYTECODE='1', OMRNED_PYTHON='/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python')
    os.makedirs(W + 'score', exist_ok=True)
    jobs = [(n, W + n + '.off.musicxml', W + n + '.on.musicxml', n) for n in PAGES]
    if words:
        jobs = [(n, W + 'words/replay/%s.store.musicxml' % n, W + 'words/replay/%s.store.ink.musicxml' % n, n + '.words')
                for n in ('bra1819', 'lit69')]
    for n, off, on, tag in jobs:
        plate = 'brahms' if n.startswith('bra') else 'litolff-fullsize'
        for p in PAGES[n]:
            stem = W + 'score/%s.p%d' % (tag, p)
            r = subprocess.run([sys.executable, '-m', 'tools.omr.staged.bar_truth', 'compare', '--plate', plate, '--page', str(p),
                                '--no-record', off, on, '--json', stem + '.json'], cwd=T, env=env, capture_output=True, text=True)
            open(stem + '.txt', 'w').write(r.stdout + r.stderr)
            check = re.search(r'right->wrong (\d+).*?unwritten->wrong (\d+)', r.stdout[r.stdout.rfind('BAR TRUTH CHECK'):])
            print(tag, 'p%d' % p, 'rc=%d' % r.returncode, 'right->wrong %s unwritten->wrong %s' % check.groups() if check else 'NO SCORE')
            for line in r.stdout.splitlines():
                if re.search(r'->\S+\s+[1-9]\d*', line) or re.match(r'\s+[A-Z]+->[A-Z]+ ', line):
                    print('   ', line.strip())
        a, b = directions(off), directions(on)
        changed = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
        same = open(off, 'rb').read() == open(on, 'rb').read()
        print(tag, 'files identical' if same else 'files differ; directions changed in %d bars' % len(changed))
        for k in changed:
            print('    %s bar(slice) %s: %s -> %s' % (k[1], k[2], a.get(k), b.get(k)))


main('words' in sys.argv[1:])
