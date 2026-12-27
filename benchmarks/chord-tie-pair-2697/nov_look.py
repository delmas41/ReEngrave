"""lane 2.697: the Novello look (no truth). Every place either rule acts on Novello pages 4, 5, 8 (runs_final/nov.pN.both.*), cropped from the page
raster, one sheet. Rule TWO: the two curves it wrote as ties (and the pairs its tilt never refused); rule ONE: the partner ties it guessed."""
import sys, json, pathlib, numpy as np
from PIL import Image, ImageDraw
S = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697"); G = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/probe-DF-r11")
tiles = []
for pg in (4, 5, 8):
    f = S / "runs_final" / ("nov.p%d.both.pairs.json" % pg)
    if not f.exists(): print("no dump for page", pg); continue
    P = json.load(open(f)); B = json.load(open(S / "runs_final" / ("nov.p%d.both.json" % pg)))
    gray = np.load(G / ("nov_gray_p%d.npy" % pg))
    guessed = {(e.get("witness") or {}).get("start"): e for e in B["verdicts"]["held_chord_tie"]["detail"]["ties"] if e.get("rule") and e["status"] == "guessed" and not e.get("run_written")}
    seen = set()
    for p in P:
        if p["rule"] == "two" and (p["result"].get("ok") or p["result"].get("why") == "a_note_moves_or_the_curve_tilts"):
            k = (p["cap"]["row"], p["cup"]["row"])
            if k in seen: continue
            seen.add(k)
            xs = [e[0] for c in ("cap", "cup") for e in p[c]["ends"]]; ys = [e[1] for c in ("cap", "cup") for e in p[c]["ends"]]
            lab = "p%d TWO %s %s" % (pg, "WRITES TIES" if p["result"].get("ok") else "refused: tilts", k[0][-4:])
        elif p["rule"] == "one" and p["result"].get("ok") and p["start"] in guessed:
            hs = [h for h in p["heads"] if set(h["keys"]) & {p["start"], p["stop"]} | (set(h["keys"]) & set(p["result"]["start_keys"] + p["result"]["stop_keys"]))]
            xs = [h["x0"] for h in hs] + [h["x1"] for h in hs]; ys = [h["y0"] for h in hs] + [h["y1"] for h in hs]
            lab = "p%d ONE guesses the other tie" % pg
        else: continue
        sp = float(p.get("sp") or 30.0); pad = 4 * sp
        x0, x1, y0, y1 = int(max(0, min(xs) - pad)), int(min(gray.shape[1], max(xs) + pad)), int(max(0, min(ys) - 5 * sp)), int(min(gray.shape[0], max(ys) + 5 * sp))
        im = Image.fromarray(gray[y0:y1, x0:x1]).convert("RGB")
        im = im.resize((max(1, im.width // 2), max(1, im.height // 2)))
        tiles.append((lab, im))
print("tiles", len(tiles))
if tiles:
    tiles = tiles[:24]
    W = max(t[1].width for t in tiles) + 10; Hh = max(t[1].height for t in tiles) + 26; cols = 4; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (W * cols, Hh * rows), "white"); d = ImageDraw.Draw(sheet)
    for i, (lab, im) in enumerate(tiles):
        x, y = (i % cols) * W, (i // cols) * Hh
        d.text((x + 4, y + 4), "%d %s" % (i + 1, lab), fill=(200, 0, 0)); sheet.paste(im, (x + 4, y + 22))
    sheet.save(S / "nov_look.png"); print("wrote", S / "nov_look.png", sheet.size)
