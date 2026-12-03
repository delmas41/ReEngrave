import json, sys
sys.path.insert(0, '.')
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lane_report as LR
W = 'out/lane-report/word-proof/work/'
for a in ('off', 'on'):
    r = load_record(('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a517bbe7a278d23eb/out/lane-report/land-on/twoon/work/litolff.on.gathered.record.json') if a=='off' else W + 'litolff.on.gathered.record.json')
    rec = r.get('record', r)
    obs = rec['observations']
    mm = [o for o in obs if 'metronome_note' in json.dumps(o.get('value', ''))[:3000] and o.get('page') == 1]
    print(a, 'metronome rows', len(mm))
    for o in mm[:2]:
        print(json.dumps(o)[:700])
    boxes = LR.glyph_boxes(obs)
    xml = open(W + 'litolff.%s.musicxml' % a).read()
    sym = LR.parse_symbols(xml, boxes)
    allp1 = sorted(set((h['rg'], h['kind'], h['measure']) for h in sym['hosts'] if h['page'] == 1))
    json.dump(allp1, open(W + 'p1.%s.json' % a, 'w'))
    print(a, 'page1 hosts', len(allp1), 'above staff0:', [(h['rg'], h['kind']) for h in sym['hosts'] if h['page'] == 1 and h['box'] and h['box'][3] < 1150])
    # metronome-note-like glyph boxes: any glyph box on page 1 above y=1150 in the record
    gb = [(k, v.get('box')) for k, v in boxes.items() if k.startswith('glyph/1/') and v.get('box') and v['box'][3] < 1150]
    print(a, 'glyph boxes on p1 above staff 0:', gb[:10])
