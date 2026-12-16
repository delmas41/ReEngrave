"""ROADMAP 2.564 -- a seeded 12 per dropping rule, cropped from the PRINT at 600 dpi (nothing drawn on the committed crop).

    python3 crops.py OUTDIR PRINTDIR [--seed 2564] [--rules 10] [--look SCRATCHDIR] [--extra FATE,FATE]

Rules: the ten exporter fates that drop the most candidates (`funnel.json`). Per rule a seeded 12: up to 8 drawn from the
drops with NO written box of their own family on the same ink, the rest from the drops that have one (so a rule whose drops
are mostly second boxes is still looked at where it could lose a note). Each crop is the dropped box's staff, the staff
lines +/- 4 spaces (widened to hold the box), 8 spaces either side, scaled x3. PRINTDIR/<rule nn>_<k>.png + seed.json.
With --look, a scratch sheet per rule with a thin box around each dropped mark (ours, for our own look; never committed)."""
import collections
import json
import os
import random
import sys

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from tools.omr.preprocessing import render_page  # noqa: E402

LIB = "/Users/seanjohnson/Desktop/ReEngrave/library"


def main(od, printdir, seed=2564, nrules=10, look=None, extra=()):
    F = json.load(open(os.path.join(od, "funnel.json")))
    cands = [json.loads(l) for l in open(os.path.join(od, "candidates.jsonl"))]
    pdf = None
    lines, spacing = {}, {}
    sd = os.path.join(od, "slices")
    for fn in os.listdir(sd):
        if not fn.endswith("observations.jsonl") and not fn.startswith("doc."):
            continue
        with open(os.path.join(sd, fn)) as fh:
            for line in fh:
                if '"quantity":"staff_lines"' in line or '"quantity":"staff_spacing"' in line \
                        or '"quantity":"document_identity"' in line:
                    r = json.loads(line)
                    if r["quantity"] == "staff_lines":
                        lines[r["subject"]] = [float(x) for x in r["value"]]
                    elif r["quantity"] == "staff_spacing":
                        spacing[r["subject"]] = float(r["value"])
                    else:
                        pdf = os.path.join(LIB, r["detail"]["edition_path"])
    rules = [r["fate"] for r in F["rules"] if r["fate"] != "bar_rest_not_placed"][:nrules] + list(extra)
    rng = random.Random(seed)
    chosen = []
    for ri, f in enumerate(rules):
        drops = sorted((c for c in cands if c["fate"] == f and c.get("box")), key=lambda c: c["key"])
        nt = [c for c in drops if not c["twin_written"]]
        tw = [c for c in drops if c["twin_written"]]
        a = rng.sample(nt, min(8, len(nt)))
        b = rng.sample(tw, min(12 - len(a), len(tw)))
        if len(a) + len(b) < 12:
            a += rng.sample([c for c in nt if c not in a], min(12 - len(a) - len(b), len(nt) - len(a)))
        for k, c in enumerate(sorted(a + b, key=lambda c: c["key"])):
            chosen.append((ri + 1, k + 1, f, c))
    os.makedirs(printdir, exist_ok=True)
    key = {"seed": seed, "method": __doc__.split("\n\n")[2], "crops": {}}
    cache = {}
    looks = collections.defaultdict(list)
    for ri, k, f, c in sorted(chosen, key=lambda j: j[3]["page"]):
        pg = c["page"]
        if pg not in cache:
            cache.clear()
            cache[pg] = Image.fromarray(render_page(pdf, pg, dpi=600).rgb).convert("RGB")
        im = cache[pg]
        ln = lines.get(c["staff"]) or [c["box"][1], c["box"][3]]
        sp = spacing.get(c["staff"]) or 16.0
        b = c["box"]
        y0 = int(min(ln[0] - 4 * sp, b[1] - 2 * sp))
        y1 = int(max(ln[-1] + 4 * sp, b[3] + 2 * sp))
        x0 = int(b[0] - 8 * sp)
        x1 = int(b[2] + 8 * sp)
        crop = im.crop((x0, y0, x1, y1))
        crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
        name = "R%02d_%02d_%s.png" % (ri, k, c["key"].replace("/", "-"))
        crop.save(os.path.join(printdir, name))
        key["crops"]["R%02d_%02d" % (ri, k)] = {"file": name, "rule": f, "key": c["key"], "kind": c["kind"], "cls": c["cls"],
                                                 "source": c["source"], "staff_kind": c["staff_kind"],
                                                 "twin_written": c["twin_written"], "overlap": c["overlap"],
                                                 "barline_gap_sp": c["barline_gap_sp"], "bar_sum": c["bar_sum"]}
        if look:
            lk = crop.copy()
            d = ImageDraw.Draw(lk)
            bx = [(b[0] - x0) * 3 - 3, (b[1] - y0) * 3 - 3, (b[2] - x0) * 3 + 3, (b[3] - y0) * 3 + 3]
            d.rectangle(bx, outline=(230, 0, 0), width=2)
            d.text((4, 4), "%02d %s" % (k, "TWIN" if c["twin_written"] else ""), fill=(0, 0, 255))
            looks[ri].append((k, lk))
    json.dump(key, open(os.path.join(printdir, "seed.json"), "w"), indent=1)
    if look:
        os.makedirs(look, exist_ok=True)
        for ri, items in looks.items():
            items.sort()
            W = max(i.width for _, i in items)
            H = max(i.height for _, i in items)
            cols = 4
            rows = (len(items) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * (W + 10), rows * (H + 10)), (255, 255, 255))
            for j, (k, i) in enumerate(items):
                sheet.paste(i, ((j % cols) * (W + 10), (j // cols) * (H + 10)))
            sheet.save(os.path.join(look, "rule%02d.png" % ri))
    print("cropped %d for rules %s" % (len(chosen), rules))


if __name__ == "__main__":
    a = sys.argv[1:]
    look = a[a.index("--look") + 1] if "--look" in a else None
    extra = a[a.index("--extra") + 1].split(",") if "--extra" in a else ()
    main(a[0], a[1], look=look, extra=extra)
