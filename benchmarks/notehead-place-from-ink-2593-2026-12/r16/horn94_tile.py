"""r16 A: Sean's tile for Litolff p4 Horn bar 94 beat 0 (glyph/4/0/4/11/7), from the pipeline's 600-dpi page raster: the Horn staff's clef
and key (its left edge, cut at ITS OWN lines -- the staff tilts) beside bar 94, x4 nearest-neighbour, one 2-px red box sized to the head's
own ink (the oval: the slur running on from it and the staff lines left out); nothing else."""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, ".")
from tools.omr.staged import head_place_second as HPS
a = np.load("/private/tmp/claude-501/s/939606582134/scratchpad/r15b/bin/bin_litolff_4.npy") < 128
sp = 15.75; box = [2086.0775, 1003.175, 2112.8525, 1026.8]
def top_line(x):
    return float(HPS.page_lines_at(a, x, 1052.0, sp)[0])
tl, tr = top_line(420), top_line(2087)
# the head's oval: ink in the box's window, staff-line rows bridged out, opened by a half-space disc (the slur's thin run falls away)
wy0, wy1, wx0, wx1 = int(box[1]) - 4, int(box[3]) + 4, int(box[0]) - 4, int(box[2]) + 4
sub = a[wy0:wy1, wx0:wx1]
yy, xx = np.mgrid[-4:5, -4:5]; op = ndi.binary_opening(ndi.binary_fill_holes(sub), structure=(xx ** 2 + yy ** 2) <= 16)
lab, n = ndi.label(op); big = max(range(1, n + 1), key=lambda i: (lab == i).sum())
ys, xs = np.where(lab == big); hx0, hx1, hy0, hy1 = xs.min() + wx0, xs.max() + wx0 + 1, ys.min() + wy0, ys.max() + wy0 + 1
up, down = int(2.5 * sp), int(4 * sp + 2.5 * sp)
right = a[int(tr) - up:int(tr) + down, 2033:2141]
left = a[int(tl) - up:int(tl) + down, 340:340 + int(10 * sp)]
img = np.hstack([left, np.zeros((left.shape[0], 12), bool), right])
im = Image.fromarray(np.where(img, 0, 255).astype(np.uint8)).convert("RGB").resize((img.shape[1] * 4, img.shape[0] * 4), Image.NEAREST)
off_x, off_y = left.shape[1] + 12 - 2033, -(int(tr) - up)
ImageDraw.Draw(im).rectangle([(hx0 + off_x) * 4 - 3, (hy0 + off_y) * 4 - 3, (hx1 + off_x) * 4 + 2, (hy1 + off_y) * 4 + 2], outline=(255, 0, 0), width=2)
im.save(sys.argv[1]); print("top line left", round(tl, 1), "at the head", round(tr, 1), "head ink rows", hy0, hy1, "cols", hx0, hx1)
