"""ROADMAP 2.479: system-start crops, cell 0 OFF vs ON drawn on the print (READ ONLY).

    python3 crops.py STEP0.json PDF OUTDIR p:s [p:s ...]

RED = cell 0's left edge OFF, ORANGE = cell 1's left edge OFF (the first barline OFF); BLUE = cell 0's left edge ON, CYAN = cell 1's left
edge ON. Where OFF and ON agree the ON line is drawn over the OFF one."""
import json, os, sys
sys.path.insert(0, ".")
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from replay import boundaries


def main():
    step0, pdf, outdir = sys.argv[1:4]
    want = {tuple(int(v) for v in a.split(":")) for a in sys.argv[4:]}
    from tools.omr.preprocessing import render_page
    d = json.load(open(step0))
    os.makedirs(outdir, exist_ok=True)
    pages = {}
    for s in d["systems"]:
        key = (s["page"], s["system"])
        if key not in want:
            continue
        if s["page"] not in pages:
            pg = render_page(pdf, s["page"], dpi=600)
            pages[s["page"]] = Image.fromarray(pg.rgb).convert("RGB")
        im = pages[s["page"]].copy()
        off, _ = boundaries(s, False)
        on, _ = boundaries(s, True)
        top = min(t["top"] for t in s["staves"]) - 60
        bot = max(t["bot"] for t in s["staves"]) + 60
        dr = ImageDraw.Draw(im)
        for x, col in ((off[0][0], (220, 0, 0)), (off[0][1], (255, 140, 0)), (on[0][0], (0, 60, 255)), (on[0][1], (0, 200, 220))):
            dr.line([(x, top), (x, bot)], fill=col, width=5)
        x0 = max(0, min(off[0][0], on[0][0]) - int(4 * s["sp"]))
        x1 = max(off[0][1], on[0][1]) + int(6 * s["sp"])
        crop = im.crop((x0, max(0, top), x1, bot))
        crop.thumbnail((900, 2400))
        crop.save(os.path.join(outdir, f"{os.path.basename(step0).split('.')[0]}_p{key[0]}_s{key[1]}.png"))


if __name__ == "__main__":
    main()
