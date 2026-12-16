"""2.583 print sheets: one per group; each tile = the staff's opening (clef, key) + the bar; print only, nothing drawn. KEY.txt beside."""
import json, pathlib, sys
from crops import *
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
rc = {p: json.load(open(SC / ('read3/on/%s.on.gathered.record.json' % p)))['record']['observations'] for p in ('brahms', 'litolff')}
cb = {}
for p, o in rc.items():
    for x in o:
        if x['quantity'] == 'cell_box': cb[(p, x['subject'])] = x['value']
def tile(plate, key):
    pg, sy, sf, ce = map(int, key.split('/'))
    box = cb[(plate, 'cell/%d/%d/%d/%d' % (pg, sy, sf, ce))]; h0 = cb[(plate, 'cell/%d/%d/%d/0' % (pg, sy, sf))]
    hw = 330 if plate == 'brahms' else 150
    a = crop(plate, pg, [h0[0], box[1], min(h0[2], h0[0] + hw), box[3]], pad=(0, 0, 0, 0)); b = crop(plate, pg, box, pad=(0, 0, 0, 0))
    im = Image.new('RGB', (a.width + 8 + b.width, max(a.height, b.height)), 'white'); im.paste(a, (0, 0)); im.paste(b, (a.width + 8, 0))
    return im.resize((900, int(im.height * 900 / im.width)), Image.LANCZOS)
G = {'1_stem_leaves_the_crop': [('brahms', '1/0/0/1'), ('brahms', '1/0/0/2')],
     '2_beams_left_open': [('brahms', '1/0/0/4'), ('brahms', '1/0/8/0'), ('litolff', '2/1/4/14'), ('litolff', '2/1/9/4')],
     '3_two_flag_boxes': [('brahms', '1/0/1/1'), ('brahms', '1/0/10/4'), ('litolff', '3/0/7/3')],
     '4_dot_or_fill': [('brahms', '1/0/5/0'), ('brahms', '1/1/6/7'), ('litolff', '3/0/3/1'), ('litolff', '2/0/1/4')],
     '5_rest_at_bar_start': [('litolff', '2/0/0/1'), ('litolff', '2/0/1/1'), ('litolff', '2/0/1/5'), ('litolff', '2/1/5/12')]}
d = {p: json.load(open(SC / 'l2583' / ('cells_%s.json' % p))) for p in ('brahms', 'litolff')}
key = []
for g, ts in G.items():
    ims = []
    for n, (p, k) in enumerate(ts, 1):
        ims.append(tile(p, k)); c = d[p].get(k) or dict(cell=list(map(int, k.split('/'))), items=[dict(where='(control: written right)', kind='value', sub='all', truth='as printed', got='same')])
        key.append('%s tile %d: %s %s page %d bar %s | %s' % (g, n, p, k, c['cell'][0], c['items'][0]['where'], '; '.join('%s %s: he has %s, file writes %s' % (i['kind'], i['sub'], i['truth'], i['got'] or 'nothing') for i in c['items'])))
    stack(ims, gap=10).save(OUT / (g + '.png'))
(OUT / 'KEY.txt').write_text('\n'.join(key) + '\n')
print('\n'.join(key))
