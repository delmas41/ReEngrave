"""2.584: ONE print sheet of the FAILURES (Litolff pp 2-3 stacks the shape reading gets wrong), saved not sent.
Print only, nothing drawn; left of the gap each tile shows its staff's clef and key (tile() copied from the manager's
out/print/questions-1217/touching_heads_cut.py)."""
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
sys.path.insert(0, "benchmarks/pair-as-one-shape-2584-2026-12"); import groups as _g  # noqa (prints nothing useful)
RAS = {}
def ras(p):
    if p not in RAS: RAS[p] = np.asarray(np.load(SC + "rgb_litolff_%d.npy" % p, mmap_mode="r"))
    return RAS[p]
def tile(r, z=2):
    im = ras(r["page"]); H, W = im.shape[:2]; u = r["u"]
    top = r["y"][0] - r["pu_true"] * u / 2.0
    y0 = int(max(0, min(top - 3.5 * u, r["y"][0] - 3 * u))); y1 = int(min(H, max(top + 7.5 * u, r["y"][-1] + 3 * u)))
    x = r["x"]; x0 = int(max(0, x - 5 * u)); x1 = int(min(W, x + 5 * u))
    ink = (im[int(top - 3):int(top + 4), :, :].min(axis=2) < 128).any(axis=0)
    run = 0; xl = x0
    for xx in range(int(x), 0, -1):
        if ink[xx]: run = 0; xl = xx
        else:
            run += 1
            if run > 3 * u: break
    s0 = int(max(0, xl - 0.8 * u)); s1 = int(min(x0, xl + 8 * u))
    gap = np.full((y1 - y0, 10, 3), 255, np.uint8)
    parts = [im[y0:y1, s0:s1], gap, im[y0:y1, x0:x1]] if s1 - s0 > 2 * u else [im[y0:y1, x0:x1]]
    t = Image.fromarray(np.concatenate(parts, axis=1)); return t.resize((t.width * z, t.height * z), Image.LANCZOS)
def font(n):
    try: return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", n)
    except Exception: return ImageFont.load_default()
res = json.load(open(sys.argv[1]))["items"]; out = sys.argv[2]
items = [r for r in res if r["kind"] != "lone" and not r.get("shape_both_right")]
items.sort(key=lambda r: (r["written"] != "right", r["page"], r["where"], r["t"]))
ts = [tile(r) for r in items]; cols = 6; w = max(t.width for t in ts) + 20; h = max(t.height for t in ts) + 40
rows = (len(ts) + cols - 1) // cols; head = 90
S = Image.new("RGB", (cols * w + 20, head + rows * h + 20), "white"); d = ImageDraw.Draw(S)
d.text((20, 12), "2.584 failures: two heads on one stem that the one-shape reading gets wrong (Litolff pp 2-3). Print only, nothing drawn.", fill="black", font=font(30))
d.text((20, 52), "Left of the gap: the staff's clef and key. Saved, not sent.", fill="black", font=font(24))
key = []
for i, (t, r) in enumerate(zip(ts, items)):
    cx = 20 + (i % cols) * w; cy = head + (i // cols) * h
    d.text((cx, cy), "%d  p%d %s" % (i + 1, r["page"], r["where"]), fill="black", font=font(22)); S.paste(t, (cx, cy + 30))
    m = r["m"]
    shape = ("read %s; height %.2f spaces; upper %+d step(s), lower %+d step(s) from his" % ("two" if m["n_heads"] == 2 else "ONE", m["height"], m["su"] - r["pu_true"], m["sl"] - r["pl_true"])) if m["ok"] else m["why"]
    key.append("%d\tp%d %s t%.1f\t%s\the has %s + %s\tfile %s/%s (%s)\tshape: %s\tgroup: %s" % (i + 1, r["page"], r["where"], r["t"], r["kind"], r["upper"], r["lower"], r["got"][0] or "-", r["got"][1] or "-", "right" if r["written"] == "right" else "wrong or incomplete", shape, _g.group(r)))
S.save(out); open(out.replace(".png", "") + "_KEY.txt", "w").write("\n".join(key) + "\n"); print(out, S.size, len(items))
