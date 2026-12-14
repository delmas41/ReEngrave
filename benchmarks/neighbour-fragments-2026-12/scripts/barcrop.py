"""One-staff crop of a whole bar (barline to barline, the staff's lines in view, its neighbours' edges as the crop cuts them): barcrop.py PLATE SLICE_DIR OUT staff/p/s/st|cell ..."""
import sys, json
import numpy as np
from PIL import Image
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
def info(slice_dir, key):
    st, cell = key.split("|"); cell = int(cell)
    page = int(st.split("/")[1]); lines = None; bars = []
    for l in open(slice_dir + "/observations.jsonl"):
        if st not in l: continue
        r = json.loads(l)
        if r.get("subject") != st: continue
        if r["quantity"] == "staff_lines": lines = r["value"]
        if r["quantity"] == "claimed_area" and r["detail"].get("owner") == "barline" and r["detail"].get("cell") == cell: bars.append(r["value"])
    return page, lines, bars
if __name__ == "__main__":
    plate, sd, out = sys.argv[1:4]; ims = []
    for key in sys.argv[4:]:
        page, lines, bars = info(sd, key)
        arr = np.load(S + "rgb_%s_%d.npy" % (plate, page), mmap_mode="r")
        sp = (lines[-1] - lines[0]) / 4
        xs = [b[0] for b in bars] + [b[2] for b in bars]
        x0, x1 = int(min(xs) - 40), int(max(xs) + 40)
        y0, y1 = int(lines[0] - 4 * sp), int(lines[-1] + 4 * sp)
        im = Image.fromarray(np.asarray(arr[y0:y1, x0:x1])).convert("RGB")
        w = 900 / im.width
        ims.append(im.resize((900, int(im.height * w))))
    H = sum(i.height for i in ims) + 10 * len(ims)
    sheet = Image.new("RGB", (900, H), "white"); y = 0
    for i in ims: sheet.paste(i, (0, y)); y += i.height + 10
    sheet.save(out); print(out, sheet.size)
