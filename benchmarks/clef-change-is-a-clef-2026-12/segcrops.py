import sys, json, collections, os
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a7cab08865c0b69d7')
import cv2
from tools.omr.preprocessing import render_page
from census import CFG
PDF = {"litolff": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate = sys.argv[1]; out = sys.argv[2]; os.makedirs(out, exist_ok=True)
wrong = json.load(open(plate + '_wrong.json'))
d = json.load(open(CFG[plate]['ext']))
sym = json.load(open(CFG[plate]['sym']))
hosts = {h['rg']: h for h in sym['hosts']}
bystaff = collections.defaultdict(list)
for h in sym['hosts']:
    bystaff['/'.join(h['rg'].split('/')[1:4])].append(h)
claims = collections.defaultdict(list)
for c in d['claims']:
    claims[c['subject'].replace('staff/', '')].append((c['value'][0], c['detail'].get('kind'), c['detail'].get('change'), c['detail'].get('standing')))
hdr = {c['subject'].replace('staff/', ''): (c['value'], c['outcome']) for c in d['clef']}
jobs = collections.defaultdict(list)
for k, l in wrong.items():
    st, used, t = k.split('|')
    jobs[int(st.split('/')[0])].append((st, used, t, l))
for pg in sorted(jobs):
    im = render_page(PDF[plate], pg).rgb
    for st, used, t, l in jobs[pg]:
        hs = bystaff[st]
        ys = [h['box'][1] for h in hs] + [h['box'][3] for h in hs]
        cy = sorted(ys)[len(ys)//2]
        xs = [hosts[r]['box'][0] for _, r, _, _ in l]
        x0 = max(0, int(min(xs)) - 1400); x1 = int(max(xs)) + 400
        y0 = max(0, int(cy) - 180); y1 = int(cy) + 180
        c = im[y0:y1, x0:x1].copy()
        for _, r, p, b in l:
            bx = hosts[r]['box']
            cv2.rectangle(c, (int(bx[0]) - x0, int(bx[1]) - y0), (int(bx[2]) - x0, int(bx[3]) - y0), (235, 111, 31), 1)
        name = f"{st.replace('/', '-')}_{used}_vs_{t}.png"
        cv2.imwrite(os.path.join(out, name), cv2.cvtColor(c, cv2.COLOR_RGB2BGR))
        print(name, 'x0', x0, 'header', hdr.get(st), 'claims', sorted([x for x in claims[st] if x[2]]), 'heads x', sorted(int(x) for x in xs)[:3], '..', int(max(xs)), [x[2] for x in l][:6])
    del im
