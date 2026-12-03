import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae6b36bd9c84ef1b8")
from tools.omr.staged import accidental_shape as AS
from scipy import ndimage as ndi

im = np.array(Image.open("/private/tmp/claude-501/s5f/p8.png").convert("L"))
ink = im < 128


def erase_lines(u, x0, x1):
    """Approximate staff-line erase: rows (in the crop) that are inked across more than 80% of the full crop width OUTSIDE [x0,x1)."""
    return u


def classify(name, box, erase_rows=()):
    x0, y0, x1, y1 = box
    u = ink[y0:y1, x0:x1].copy()
    for r in erase_rows:
        u[r[0] - y0:r[1] - y0, :] = False
    ys, xs = np.nonzero(u)
    img = np.where(u, 0, 255).astype(np.uint8)
    m = AS.measure(img, (0, 0, u.shape[1], u.shape[0]))
    c = AS.classify(m)
    print(name, box, "ink px", int(u.sum()), "->", m, c)
    return u


# the sharp left of the half note: by eye its own ink x 1797-1820, y 1245-1294 (letters below 1295)
classify("2823 sharp only, cut above the letters", (1797, 1245, 1820, 1295))
classify("2823 sharp only, staff line rows 1247-1251 erased", (1797, 1245, 1820, 1295), [(1247, 1252)])
classify("2823 whole stroke box (sharp + i + accent)", (1786, 1242, 1821, 1315))
# controls: sharps the reader reads
classify("2314 read sharp (boxed)", (1592, 1244, 1615, 1287))
classify("2314 read sharp, staff line erased", (1592, 1244, 1615, 1287), [(1247, 1252)])
# negative: the half note's head and its ledger line (no sharp)
classify("half-note head box (not a sharp)", (1816, 1254, 1842, 1272))
