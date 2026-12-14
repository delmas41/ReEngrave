"""Group the scorer's slur's-own items into slur cases (start..stop on one staff), print truth + written per bar, crop the print."""
import sys, json, pathlib, collections
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/sc")
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3d8a66d0f3a7060d")
import bt
import fitz
from PIL import Image, ImageDraw
S = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad")
R = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261213-night/compare/rank")
plate = sys.argv[1]
d = json.load(open(S / "sc" / (plate + ".json")))
truth = bt.load_truth(plate)
tb = {}
for (pl, page), bars in truth.items():
    for b in bars:
        p = b["place"]; tb[(page, p["system"], p["staff"], p["cell"])] = b
w = bt.read_written((R / (plate + ".tag-all.musicxml")).read_text())
items = [i for i in d["items"] if i.get("loss") == "slur's own" and i["verdict"] != "right"]
# sequence of bars per staff name
order = sorted(tb, key=lambda k: (tb[k]["place"]["staff_name"], k[0], k[1], k[3]))
def key(i): return (i["page"], i["system"], i["staff"], i["cell"])
bystaff = collections.defaultdict(list)
for i in items:
    bystaff[tb[key(i)]["place"]["staff_name"]].append(i)
cases = []
for nm, its in bystaff.items():
    its.sort(key=lambda i: (i["page"], i["system"], i["cell"], i["t"] if i["t"] is not None else 0, 0 if "start" in i["sub"] else 1))
    extra = [i for i in its if i["verdict"] == "wrong" and i["truth"] == "none"]
    miss = [i for i in its if not (i["verdict"] == "wrong" and i["truth"] == "none")]
    for grp, tag in ((miss, "U"), (extra, "E")):
        openc = []
        for i in grp:
            nm_ = (i["got"] if tag == "E" else i["truth"])
            if nm_ in ("slur-start",):
                c = dict(kind=tag, staff=nm, items=[i]); cases.append(c); openc.append(c)
            elif nm_ == "slur-through":
                if openc: openc[-1]["items"].append(i)
                else:
                    c = dict(kind=tag, staff=nm, items=[i]); cases.append(c); openc.append(c)
            else:
                # a stop closes the earliest open case
                if openc:
                    c = openc.pop(0); c["items"].append(i)
                else:
                    cases.append(dict(kind=tag, staff=nm, items=[i]))
            if tag == "U" and nm_ == "slur-stop" and False: pass
    if tag: pass
cases.sort(key=lambda c: (key(c["items"][0])))
LR = __import__("tools.omr.staged.lane_report", fromlist=["x"])
doc = fitz.open(str(LR.LIB / LR.PLATES[plate]["pdf"]))
outd = S / "l2512" / "crops" / plate; outd.mkdir(parents=True, exist_ok=True)
rows = []
for n, c in enumerate(cases):
    ks = sorted({key(i) for i in c["items"]})
    print("\n#%d %s %s %s" % (n, c["kind"], c["staff"], " ".join("%s:%s" % (i["where"].split(" bar ")[1], i["sub"] + ("@%s" % i["t"] if i["t"] is not None else "") + "/" + i["root_seen"]) for i in c["items"])))
    # neighbour bars: one before first and after last on the same system
    allk = set(ks)
    for k in ks:
        for dc in (-1, 1):
            k2 = (k[0], k[1], k[2], k[3] + dc)
            if k2 in tb: allk.add(k2)
    for k in sorted(allk):
        b = tb[k]; g = w.bars.get(k) or {}
        print("   p%d s%d st%d c%d bar %s | T %s || %s" % (k + (b["place"]["bar"], b["events"], b.get("marks"))))
        print("      W marks %s red %s" % (g.get("marks"), g.get("red_marks")))
    # crop per (page, system)
    ims = []
    for ps in sorted({k[:3] for k in ks}):
        bx = [tb[k]["place"]["cell_box_page_px"] for k in sorted(allk) if k[:3] == ps]
        x0 = min(b[0] for b in bx); x1 = max(b[2] for b in bx); y0 = min(b[1] for b in bx); y1 = max(b[3] for b in bx)
        h = y1 - y0; y0 -= 0.35 * h; y1 += 0.35 * h
        pix = doc[ps[0]].get_pixmap(dpi=600, colorspace=fitz.csGRAY, clip=fitz.Rect(x0 * .12, y0 * .12, x1 * .12, y1 * .12))
        im = Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB")
        if im.width > 1800:
            im = im.resize((1800, int(im.height * 1800 / im.width)))
        ims.append(im)
    W = max(i.width for i in ims); H = sum(i.height for i in ims) + 10 * (len(ims) - 1)
    out = Image.new("RGB", (W, H), "white"); y = 0
    for im in ims:
        out.paste(im, (0, y)); y += im.height + 10
    out.save(outd / ("c%02d.png" % n))
    rows.append(dict(n=n, kind=c["kind"], staff=c["staff"], items=[dict((k, i[k]) for k in ("page", "system", "staff", "cell", "sub", "truth", "got", "t", "root_seen", "where")) for i in c["items"]]))
json.dump(rows, open(S / "l2512" / ("cases-%s.json" % plate), "w"), indent=1)
print("\ncases", len(cases), collections.Counter(c["kind"] for c in cases))
