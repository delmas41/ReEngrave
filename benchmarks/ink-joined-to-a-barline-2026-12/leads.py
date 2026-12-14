"""ROADMAP 2.476: the 20 leads the lanes already hold (Sean's 12 naturals of 2.467 and the 8 'single sign never boxed' of 2.467 that stand on census pages),
each probed on the raster: what stands left of the note, is it one piece with the barline's ink, with another sign, or alone. Read only.
    PYTHONPATH=. python3 benchmarks/ink-joined-to-a-barline-2026-12/leads.py OUTDIR"""
import sys, json, pathlib, collections
import numpy as np, cv2
sys.path.insert(0, "benchmarks/ink-joined-to-a-barline-2026-12"); sys.path.insert(0, ".")
import units as U, inklib as I, viz
from PIL import Image, ImageDraw

K = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a301da52cc5ceaacd/out/print/2467-keys/"
PAL = [(230, 25, 75), (60, 180, 75), (0, 130, 200), (245, 130, 48), (145, 30, 180), (70, 240, 240), (240, 50, 230), (128, 128, 0), (0, 128, 128)]


def leads():
    out = []
    for f, tag in (("natural-beside-a-sign.key.json", "N"), ("sign-never-boxed.key.json", "S")):
        for i, x in enumerate(json.load(open(K + f)), 1):
            if x["label"].startswith("part_key"):
                continue
            out.append(dict(tag=f"{tag}{i}", plate=x["plate"], page=x["page"], box=x["box"], lines=x.get("lines"), label=x["label"]))
    return out


def probe(P, ld):
    sp = P.sp
    nb = ld["box"]; cy = (nb[1] + nb[3]) / 2
    D = cv2.distanceTransform((~P.mi).astype(np.uint8), cv2.DIST_L2, 3)
    x0, x1 = int(nb[0] - 4.0 * sp), int(nb[0] + 0.1 * sp)
    ys0, ys1 = int(nb[1] - 2.2 * sp), int(nb[3] + 2.2 * sp)
    lab = P.lab[ys0:ys1, x0:x1]
    d = D[ys0:ys1, x0:x1]
    pcs = []
    for l in np.unique(lab[lab > 0]):
        m = lab == l
        n = int(m.sum())
        if n < 25:
            continue
        ys, xs = np.nonzero(m)
        pcs.append(dict(label=int(l), px=n, bbox=[int(xs.min() + x0), int(ys.min() + ys0), int(xs.max() + x0), int(ys.max() + ys0)],
                        d_min=round(float(d[m].min()), 1), hug=int((m & (d <= 0.25 * sp)).sum()), adj=int(l) in P.adj,
                        w_sp=round((xs.max() - xs.min() + 1) / sp, 2), h_sp=round((ys.max() - ys.min() + 1) / sp, 2)))
    return sorted(pcs, key=lambda p: -p["px"])


def pieces_panel(P, ld, pcs, scale=3):
    sp = P.sp; nb = ld["box"]
    X0, X1 = int(nb[0] - 6 * sp), int(nb[2] + 2 * sp); Y0, Y1 = int(nb[1] - 3 * sp), int(nb[3] + 3 * sp)
    a = np.full((Y1 - Y0, X1 - X0, 3), 255, np.uint8)
    a[P.ink[Y0:Y1, X0:X1]] = (200, 200, 200)
    col = {p["label"]: PAL[i % len(PAL)] for i, p in enumerate(pcs)}
    sub = P.lab[Y0:Y1, X0:X1]
    for l, c in col.items():
        a[sub == l] = c
    a[P.mi[Y0:Y1, X0:X1] & P.ink[Y0:Y1, X0:X1]] = (0, 0, 0)
    im = Image.fromarray(a).resize((a.shape[1] * scale, a.shape[0] * scale), Image.NEAREST)
    ImageDraw.Draw(im).rectangle([(nb[0] - X0) * scale, (nb[1] - Y0) * scale, (nb[2] - X0) * scale, (nb[3] - Y0) * scale], outline=(30, 90, 255), width=2)
    return im


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    cache = {}
    res = []
    tiles = []
    for ld in leads():
        key = (ld["plate"], ld["page"])
        if key not in cache:
            cache.clear(); cache[key] = U.build(*key)[0]
        P = cache[key]
        pcs = probe(P, ld)
        res.append(dict(tag=ld["tag"], label=ld["label"], plate=ld["plate"], page=ld["page"], pieces=pcs))
        print(ld["tag"], ld["label"], [(p["px"], p["d_min"], p["hug"], p["w_sp"], p["h_sp"]) for p in pcs[:4]], flush=True)
        tiles.append(pieces_panel(P, ld, pcs))
    json.dump(res, open(out / "leads.json", "w"), indent=1)
    for i in range(0, len(tiles), 6):
        viz.sheet(tiles[i:i + 6], 3).save(out / f"leads_{i // 6 + 1}.png")
