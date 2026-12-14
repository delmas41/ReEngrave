"""known sites from the three earlier traces (494 cases.tsv causes A+B, 490 FINDINGS list, 491 cases.tsv note rows) -> (page, part, bar)"""
import re, csv, pickle, collections
REF = '/private/tmp/claude-501/s/939606582134/scratchpad/ref/'
INST = {'Flutes': 'Fl', 'Oboes': 'Ob', 'Clarinets': 'Cl', 'Bassoons': 'Bn', 'Horns': 'Hn', 'Trumpets': 'Tp', 'Violin II': 'Vn2', 'Violin I': 'Vn1', 'Viola': 'Va'}
PART = {'Fl': 'P1', 'Ob': 'P2', 'Cl': 'P3', 'Bn': 'P4', 'Hn': 'P5', 'Tp': 'P6', 'Vn1': 'P8', 'Vn2': 'P9', 'Va': 'P10'}

def known():
    k = {}
    def pg(bar): return 3 if int(bar) >= 49 else 2
    def add(src, page, ins, bar): k.setdefault((page, ins, int(bar)), set()).add(src)
    for r in csv.DictReader(open(REF + 'cases494.tsv'), delimiter='\t'):
        if r['cause'][0] in 'AB':
            m = re.match(r'(.+) bar (\d+)', r['where']); add('494', pg(m.group(2)), INST[m.group(1)], m.group(2))
    for r in csv.DictReader(open(REF + 'cases491.tsv'), delimiter='\t'):
        if r['plate'].startswith('litolff') and 'NOTE' in r['first_loss']:
            m = re.match(r'(.+) bar (\d+)', r['where']); add('491', int(r['plate'][-1]), INST[m.group(1)], m.group(2))
    for s in ['Cl 19', 'Hn 32', 'Fl 48', 'Ob 41', 'Ob 45', 'Bn 40', 'Cl 55', 'Hn 50', 'Tp 52', 'Va 52', 'Vn1 20', 'Vn2 20', 'Bn 48', 'Ob 49', 'Cl 47', 'Va 46', 'Va 47', 'Va 48', 'Va 49', 'Va 55']:
        a, b = s.split(); add('490', pg(b), a, b)
    return k
