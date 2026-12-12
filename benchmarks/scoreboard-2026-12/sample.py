"""ROADMAP 2.435 (read-only): seeded RANDOM print samples drawn from the WHOLE of each top share of a board bucket, cut as crops.

    python3 benchmarks/scoreboard-2026-12/sample.py --plate litolff --board DIR/litolff.board.json [--n 20] [--seed 2435]

For every bucket and every label ranked in its top 5 (per plate), draw n items (all when fewer) with random.Random(seed) from the whole
label -- never from a cluster or another list -- and cut one crop per item from the rendered print (render_page, 600 dpi):
  red/unread/partial bars: the bar's own cell box (thin grey box = the bar), with the staff's left margin (clef/key) beside it;
  unwritten notes / written notes: a window round the head box (thin box = the head box), with the staff's left margin beside it.
Nothing of ours is drawn except that thin box.  Writes out/print/2435/<plate>/<bucket>/<label>/NN.png, a montage per label, and
sheet.json listing each item with what the FILE wrote there (rows), for the reader to compare against the print.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
TOP = 5


def pick(board, n, seed):
    """{(bucket, label): [items]} -- top-5 labels per bucket, n random items each from the whole label."""
    out = {}
    specs = {"red_bars": ("label", board["red_bars"]), "unread_bars": ("label", board["unread_bars"]),
             "partial_bars": ("cause", board["partial_bars"]), "unwritten_notes": ("first_cause", board["unwritten_notes"])}
    for bucket, (field, items) in specs.items():
        c = collections.Counter(x[field] for x in items)
        for lab, _ in c.most_common(TOP):
            pool = [x for x in items if x[field] == lab]
            rng = random.Random("%s|%s|%s|%s" % (seed, board["plate"], bucket, lab))
            out[(bucket, lab)] = rng.sample(pool, min(n, len(pool)))
    return out


def written_sample(board, sym, n, seed):
    """n written NOTES drawn at random from every note the file writes (for wrong pitch / wrong value on the print)."""
    notes = [h for h in sym["hosts"] if h["kind"] == "note"]
    rng = random.Random("%s|%s|written" % (seed, board["plate"]))
    return rng.sample(notes, n)


def main(argv=None):
    import cv2
    import numpy as np
    from tools.omr.preprocessing import render_page
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", required=True)
    ap.add_argument("--board", required=True)
    ap.add_argument("--symbols", required=True)
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--written", type=int, default=25)
    ap.add_argument("--seed", default="2435")
    ap.add_argument("--out", default=str(ROOT / "out" / "print" / "2435"))
    a = ap.parse_args(argv)
    board = json.load(open(a.board))
    sym = json.load(open(a.symbols))
    picks = pick(board, a.n, a.seed)
    picks[("written_notes", "random")] = written_sample(board, sym, a.written, a.seed)
    hosts_by_bar = collections.defaultdict(list)
    for h in sym["hosts"]:
        p = h["rg"].split("/")
        hosts_by_bar["/".join(p[1:5])].append(h)
    cells = {}
    for b in board["red_bars"] + board["unread_bars"]:
        if b.get("cell_box"):
            cells[b["bar"]] = b["cell_box"]
    geo = board.get("staff_geo", {})
    SCALE = {"litolff": 3.0, "brahms": 1.5}[a.plate]
    # where to cut: (page, rect, box-to-draw, staff key for the header strip)
    jobs = []
    for (bucket, lab), items in picks.items():
        for i, it in enumerate(items):
            if bucket in ("red_bars", "unread_bars", "partial_bars"):
                pg = int(it["bar"].split("/")[0])
                st = "/".join(it["bar"].split("/")[:3])
                cb = it.get("cell_box") or cells.get(it["bar"])
                if not cb:
                    hs = hosts_by_bar.get(it["bar"], [])
                    if not hs:
                        continue
                    cb = [min(h["box"][0] for h in hs) - 40, min(h["box"][1] for h in hs) - 60,
                          max(h["box"][2] for h in hs) + 40, max(h["box"][3] for h in hs) + 60]
                sp = (geo.get(st, {}).get("staff_lines") or [0, 16])
                sp = (sp[-1] - sp[0]) / 4.0 if len(sp) == 5 else 16.0
                rect = [cb[0] - 2 * sp, cb[1], cb[2] + 2 * sp, cb[3]]
                box = cb
            else:
                key = it.get("key") or it.get("rg")
                st = "/".join(key.split("/")[1:4])
                pg = int(it["page"])
                b = it["box"]
                lines = geo.get(st, {}).get("staff_lines") or [b[1] - 30, b[1] + 30]
                sp = (lines[-1] - lines[0]) / 4.0 if len(lines) == 5 else 16.0
                cx = (b[0] + b[2]) / 2
                rect = [cx - 8 * sp, min(lines[0], b[1]) - 4 * sp, cx + 8 * sp, max(lines[-1], b[3]) + 4 * sp]
                box = b
            jobs.append((pg, bucket, lab, i, it, rect, box, st, sp))
    tiles = collections.defaultdict(dict)
    for pg in sorted({j[0] for j in jobs}):
        im = render_page(PDF[a.plate], pg).rgb
        H, W = im.shape[:2]
        for (p, bucket, lab, i, it, rect, box, st, sp) in jobs:
            if p != pg:
                continue
            x0, y0, x1, y1 = [int(round(v)) for v in rect]
            x0, y0 = max(0, x0), max(0, y0)
            x1, y1 = min(W, x1), min(H, y1)
            c = im[y0:y1, x0:x1].copy()
            bx = [int(round(v)) for v in box]
            cv2.rectangle(c, (bx[0] - x0, bx[1] - y0), (bx[2] - x0, bx[3] - y0), (31, 111, 235), 1)
            sx0 = int((geo.get(st, {}).get("staff_extent") or [x0])[0]) - int(sp)
            hdr = im[y0:y1, max(0, sx0):max(0, sx0) + int(9 * sp)].copy()
            c = cv2.resize(c, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_CUBIC)
            hdr = cv2.resize(hdr, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_CUBIC)
            hdr = hdr[:c.shape[0]]
            sep = np.full((c.shape[0], 10, 3), 160, np.uint8)
            t = np.concatenate([hdr, sep, c], axis=1)
            tiles[(bucket, lab)][i] = (t, x0, hdr.shape[1] + 10)
        del im
    root = pathlib.Path(a.out) / a.plate
    loose = collections.defaultdict(dict)
    for x in board.get("loose", []):
        loose[x["part"]].setdefault(x["kind"], []).append((int(x["measure"]) if str(x["measure"]).isdigit() else 0, x["value"]))

    def at(part, kind, meas):
        v = None
        for m, val in sorted(loose[part].get(kind, [])):
            if m <= meas:
                v = val
        return v
    sheet = []
    for (bucket, lab), items in picks.items():
        d = root / bucket / lab.replace("|", "__").replace(":", "_")
        d.mkdir(parents=True, exist_ok=True)
        imgs = []
        for i, it in enumerate(items):
            if i not in tiles[(bucket, lab)]:
                continue
            t, x0, hw = tiles[(bucket, lab)][i]
            cv2.putText(t, "%02d" % i, (4, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 0, 0), 2)
            cv2.imwrite(str(d / ("%02d.png" % i)), cv2.cvtColor(t, cv2.COLOR_RGB2BGR))
            imgs.append(t)
            tx = lambda cx: int((cx - x0) * SCALE + hw)
            row = {"bucket": bucket, "label": lab, "i": i, "file": str(d / ("%02d.png" % i))}
            if bucket in ("red_bars", "unread_bars", "partial_bars"):
                hs = sorted(hosts_by_bar.get(it["bar"], []), key=lambda h: h["cx"])
                meas = int(it["measure"]) if str(it["measure"]).isdigit() else 0
                row.update({"bar": it["bar"], "part": it["part"], "measure": it["measure"], "words": it.get("words"),
                            "file_clef_key_time": [at(it["part"], k, meas) for k in ("clef", "key", "time")],
                            "written": [[h["kind"], h.get("type"), h.get("pitch"), h.get("onset"), h.get("voice"),
                                         tx(h["cx"]), "blue" if h["blue"] else ""] for h in hs]})
                for k in ("refused_heads", "head_fates", "unread_glyphs", "exporter_why"):
                    if it.get(k):
                        row[k] = it[k]
            elif bucket == "written_notes":
                meas = int(it["measure"]) if str(it["measure"]).isdigit() else 0
                row.update({"glyph": it["rg"], "part": it["part"], "measure": it["measure"], "pitch": it.get("pitch"),
                            "type": it.get("type"), "sub": it.get("sub"), "blue": it["blue"], "chord": it.get("chord"),
                            "file_clef_key_time": [at(it["part"], k, meas) for k in ("clef", "key", "time")]})
            else:
                row.update({"key": it["key"], "fate": it["fate"], "first_cause": it["first_cause"]})
            sheet.append(row)
        if imgs:
            per = 2 if bucket in ("red_bars", "unread_bars", "partial_bars") else 4
            w = max(t.shape[1] for t in imgs)
            col = [np.concatenate([t, np.full((t.shape[0], w - t.shape[1], 3), 255, np.uint8)], axis=1) for t in imgs]
            for k in range(0, len(col), per):
                part = col[k:k + per]
                m = part[0]
                for t in part[1:]:
                    m = np.concatenate([m, np.full((12, w, 3), 255, np.uint8), t], axis=0)
                cv2.imwrite(str(d / ("montage_%02d.png" % (k // per))), cv2.cvtColor(m, cv2.COLOR_RGB2BGR))
    json.dump(sheet, open(root / "sheet.json", "w"), indent=1)
    print(len(sheet), "items;", collections.Counter((r["bucket"], r["label"]) for r in sheet))


if __name__ == "__main__":
    main()
