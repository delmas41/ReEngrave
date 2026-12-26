"""Score each arm's written file against his truth (the carried full-size truth for Litolff), keep the tie and slur items. usage: items.py ARMDIR ARM OUT"""
import sys, json, pathlib, os
sys.path.insert(0, '.')
from tools.omr.staged import bar_truth as BT
S = '/private/tmp/claude-501/s/939606582134/scratchpad'
armdir, arm, outp = sys.argv[1:4]
ORIG = BT.TRUTH_DIR
BT.EDITION_OF['litolff-fullsize'] = 'imslp575951'
BT.PLATE_OF_EDITION['imslp575951'] = 'litolff-fullsize'
out = []
for plate, pages, tag in (('litolff-fullsize', [1, 3], 'f013'), ('litolff-fullsize', [2, 5, 9], 'f0259'), ('litolff-fullsize', [7, 8], 'f078'), ('brahms', [1, 4], 'br014')):
    if os.environ.get('TAGS') and tag not in os.environ['TAGS'].split(','):
        continue
    f = '%s/%s.%s.musicxml' % (armdir, tag, arm)
    BT.TRUTH_DIR = ORIG if plate == 'brahms' else pathlib.Path(S + '/fs2608/truth')
    truth = BT.load_truth(plate)
    rec = BT.sibling_record(f)
    r = BT.score_file(pathlib.Path(f).read_text(), plate, pages, truth, record=rec)
    for it in r['items']:
        it['plate'] = plate; it['tag'] = tag
    out += [i for i in r['items'] if i['kind'] in ('tie', 'slur', 'pitch')]
    print(plate, tag, pages, 'paired_by', r.get('paired_by'), BT.tally([i for i in r['items'] if i['kind'] in ('tie', 'slur')]))
json.dump(out, open(outp, 'w'), default=str)
