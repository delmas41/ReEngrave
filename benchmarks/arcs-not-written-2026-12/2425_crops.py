"""2.425 scratch: print crops of a stacked-arcs group at a system break: end of system A on its staff over the start of the next system's staff.
No drawing of ours. usage: 2425_crops.py PLATE RECORD PAGES RUNA RUNB OUT.png   (RUNx like staff/4/1/11)"""
import sys, json
sys.path.insert(0, ".")
import cv2, numpy as np
from tools.omr.preprocessing import render_page
from tools.omr.staged.judged import iter_array
from tools.omr.staged.lane_report import page_of
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate, rp, pages, a, b, out = sys.argv[1:7]
pages = {int(x) for x in pages.split(",")}
cells = {}
for o in iter_array(rp, "observations"):
    if o.get("quantity") == "cell_box" and isinstance(o.get("value"), list) and page_of(o.get("subject")) in pages:
        p = o["subject"].split("/")
        cells.setdefault("staff/%s/%s/%s" % (p[1], p[2], p[3]), []).append(o["value"])
tiles = []
for run, side in ((a, "right"), (b, "left")):
    bs = cells[run]
    pg = int(run.split("/")[1])
    im = render_page(PDF[plate], pg).rgb
    y0 = int(min(x[1] for x in bs)) - 70; y1 = int(max(x[3] for x in bs)) + 70
    if side == "right":
        x1 = int(max(x[2] for x in bs)) + 60; x0 = x1 - 900
    else:
        x0 = int(min(x[0] for x in bs)) - 40; x1 = x0 + 900
    tiles.append(im[max(0, y0):y1, max(0, x0):x1].copy())
w = max(t.shape[1] for t in tiles)
tiles = [np.pad(t, ((0, 6), (0, w - t.shape[1]), (0, 0)), constant_values=255) for t in tiles]
cv2.imwrite(out, cv2.cvtColor(np.vstack(tiles), cv2.COLOR_RGB2BGR))
print(out)
