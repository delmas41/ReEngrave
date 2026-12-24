"""crop the grey page around a box, wide margin, upscale, for our own look. usage: zoom6.py PL page x0 y0 x1 y1 OUT [scale] [lines y,y,..]"""
import sys, numpy as np, cv2
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, p = sys.argv[1], int(sys.argv[2]); x0, y0, x1, y1 = [int(float(t)) for t in sys.argv[3:7]]; OUT = sys.argv[7]
s = float(sys.argv[8]) if len(sys.argv) > 8 else 3.0
g = np.load(f"{L}/r3/ras/{PL}.p{p}.npz")["gray"][y0:y1, x0:x1]
c = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
c = cv2.resize(c, (int(c.shape[1] * s), int(c.shape[0] * s)), interpolation=cv2.INTER_NEAREST)
# a ruler every 10 px on the left edge (for our own look only)
for y in range(0, g.shape[0], 10):
    cv2.line(c, (0, int(y * s)), (int(6 if y % 50 else 14), int(y * s)), (255, 0, 0), 1)
    if y % 50 == 0: cv2.putText(c, str(y0 + y), (16, int(y * s) + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 0, 0), 1)
cv2.imwrite(OUT, c)
