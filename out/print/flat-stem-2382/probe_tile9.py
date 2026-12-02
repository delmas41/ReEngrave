"""2.382 step 0 (STAGED, look only): re-adjudicate one cached one-page slice and list every box, verdict and ink owner standing on a
named glyph's ink.   python3 out/print/flat-stem-2382/probe_tile9.py [PLATE PAGE GLYPH]   (default: Brahms p10 size-rules tile 9)"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "out/print/note-length-2381"))
import probe as P  # noqa: E402

plate, page, glyph = ("brahms", 10, "glyph/10/0/6/2/5")
if len(sys.argv) > 3:
    plate, page, glyph = sys.argv[1], int(sys.argv[2]), sys.argv[3]
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import ink_owner as IO  # noqa: E402
from tools.omr.staged.review import rerun as RR  # noqa: E402

rec = LR.load_slices(P.cut(plate, page))
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
r = log.to_json()
boxes = LR.glyph_boxes(r["observations"])
tb = boxes[glyph]["box"]
print("tile box", tb, boxes[glyph].get("cls"))


def hit(b):
    return not (b[2] < tb[0] or b[0] > tb[2] or b[3] < tb[1] or b[1] > tb[3])


near = {g: v for g, v in boxes.items() if hit(v["box"])}
own = IO.InkOwners.from_record(r, page)
for g, v in near.items():
    print(g, v.get("cls"), [round(x) for x in v["box"]])
    try:
        print("   of_box", own.of_box(g))
    except Exception as e:  # noqa: BLE001
        print("   of_box err", e)
    for ver in r["verdicts"]:
        if ver.get("subject") == g:
            print("   V", ver["quantity"], ver.get("outcome") or ver.get("kind"), str(ver.get("value"))[:80], ver.get("reason"), ver.get("decider"))
for o in r["observations"]:
    if o.get("quantity") == "claimed_area":
        b = (o.get("detail") or {}).get("box") or o.get("value")
        try:
            if hit([float(x) for x in b[:4]]):
                print("CLAIM", o["subject"], json.dumps(o, default=str)[:500])
        except Exception:  # noqa: BLE001
            pass
print("---- stroke-owner rows for strokes 20-23")
for ver in r["verdicts"]:
    if ver.get("id") in ("vrd:092840", "vrd:092849"):
        st = (ver.get("detail") or {}).get("strokes") or {}
        for k in ("20", "21", "22", "23"):
            print(ver["id"], ver["subject"], k, json.dumps(st.get(k), default=str)[:700])
print("---- cell strokes 20-23 (touches)")
STROKE_BASE = 375000
for o in r["observations"]:
    if o.get("quantity") == "stroke" and str(o.get("subject", "")).startswith("glyph/10/0/6/2/3750"):
        d = o.get("detail") or {}
        print(o["subject"], o.get("value"), "len", d.get("length_spaces"), "th", d.get("thickness_spaces"), "touches", d.get("touches"), "cut", d.get("cut"))
