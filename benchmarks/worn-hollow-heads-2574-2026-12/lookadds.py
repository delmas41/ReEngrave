"""2.574: sheets of the reader's own proposals (print, the candidate's head window in red = the reader's box). Study only."""
import json, sys, random, numpy as np
from PIL import Image, ImageDraw
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
def tile(plate, pg, mid, sp, box=None, scale=5, half=(2.5, 2.5), label=''):
    b = np.load(S + 'l2573/bin_%s_%d.npy' % (plate, pg))
    x0, y0 = int(mid[0] - half[0] * sp), int(mid[1] - half[1] * sp); x1, y1 = int(mid[0] + half[0] * sp), int(mid[1] + half[1] * sp)
    x0, y0 = max(0, x0), max(0, y0)
    im = Image.fromarray(b[y0:y1, x0:x1]).convert('RGB').resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
    d = ImageDraw.Draw(im)
    if box: d.rectangle([(box[0] - x0) * scale, (box[1] - y0) * scale, (box[2] - x0) * scale, (box[3] - y0) * scale], outline=(255, 0, 0), width=2)
    d.text((3, 3), label, fill=(0, 0, 255))
    return im
def sheet(ims, name, cols=8):
    w = max(i.size[0] for i in ims); h = max(i.size[1] for i in ims); R = (len(ims) + cols - 1) // cols
    out = Image.new('RGB', (cols * w, R * h), (200, 200, 200))
    for i, im in enumerate(ims): out.paste(im, ((i % cols) * w, (i // cols) * h))
    out.save(S + 'l2574/look/' + name + '.png')
if __name__ == '__main__':
    K = json.load(open(S + 'l2574/knock.json'))
    plate = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    a = [x for x in K['adds'] if x['plate'] == plate]
    random.seed(1); a = random.sample(a, min(n, len(a)))
    sp = 15.8 if plate == 'litolff' else 27.5
    ims = [tile(x['plate'], x['page'], x['mid'], sp, [x['mid'][0] - .65 * sp, x['mid'][1] - .5 * sp, x['mid'][0] + .65 * sp, x['mid'][1] + .5 * sp],
                scale=5 if plate == 'litolff' else 3, label='%d %.2f %s' % (i, x['slit'], 'F' if x['in_flag'] else '')) for i, x in enumerate(a)]
    sheet(ims, 'adds_' + plate)
