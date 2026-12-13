"""ROADMAP 2.454 -- for each WRONG pitch whose written step differs from the truth: the five staff lines measured on the PRINT
at the head's own x (columns just left and right of its box, the line rows found by ink near the staff's lines), the head's
box centre and its ink centre, and the position each would give. Says whether the step was lost to the staff grid (tilt:
the local lines put the box on the truth step) or to the box itself (the box sits on the wrong step against the local lines).

    PYTHONPATH=. python3 benchmarks/litolff-pitch-by-cause-2026-12/local_lines.py --read DIR --page 2 --record FILE
"""
import argparse
import importlib.util
import json
import pathlib
import re

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("bt_tiles", str(HERE / "tiles.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

N = "CDEFGAB"
TOP = {"treble": ("F", 5), "bass": ("A", 3), "alto": ("G", 4), "tenor": ("E", 4)}


def di(p):
    m = re.match(r"([A-G])[#bn]*(-?\d)", p)
    return int(m.group(2)) * 7 + N.index(m.group(1))


def truth_pos(pitch, clef):
    s, o = TOP[clef]
    return (o * 7 + N.index(s)) - di(pitch)


def local_lines(A, lines, sp, xs):
    """The five line rows at columns `xs`, each found as the darkest row within a third of a space of the staff's line."""
    prof = (A[:, xs] < 128).mean(1)
    out = []
    for L in lines:
        lo, hi = int(L - sp * 0.45), int(L + sp * 0.45) + 1
        seg = prof[lo:hi]
        if seg.max() < 0.5:
            return None
        rows = np.nonzero(seg >= max(0.5, seg.max() * 0.8))[0]
        out.append(lo + (rows.min() + rows.max()) / 2.0)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--read", required=True)
    ap.add_argument("--page", type=int, required=True)
    ap.add_argument("--record", required=True)
    ap.add_argument("--rows", help="census rows file (default census-p<page>.json); with --all rows, prints a summary")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    rd = pathlib.Path(a.read)
    rows = [r for r in json.loads((pathlib.Path(a.rows) if a.rows else rd / ("census-p%d.json" % a.page)).read_text())
            if r.get("rg") and r["written"] != "REST"]
    from collections import Counter
    tally = Counter()
    want = {r["rg"] for r in rows}
    staves = {}
    clefs = {}
    info = {g: {} for g in want}
    rec = json.loads(pathlib.Path(a.record).read_text())
    for o in rec["observations"]:
        s = o["subject"]
        if s.startswith("staff/%d/" % a.page) and o["quantity"] == "staff_lines":
            staves[s] = o["value"]
        if s in want:
            q = o["quantity"]
            if q == "notehead_staff_position":
                info[s]["pos"] = o["value"]
            elif q == "glyph_box":
                info[s]["box"] = (o.get("detail") or {}).get("bbox_page_px")
            elif q == "head_ink" and (o.get("detail") or {}).get("trimmed"):
                info[s]["ink"] = o["detail"]["trimmed"]
    for v in rec["verdicts"]:
        if v["quantity"] == "clef" and v["subject"].startswith("staff/%d/" % a.page) and v.get("value"):
            clefs[v["subject"]] = v["value"]
    img = np.asarray(T.page_image("litolff", a.page))
    for r in rows:
        g = r["rg"]
        i = info[g]
        st = "staff/%d/%d/%d" % (a.page, r["system"], r["staff_idx"])
        ln = staves.get(st)
        clef = clefs.get(st)
        box = i.get("box")
        if not ln or not box or clef not in TOP:
            print(r["staff"], r["bar"], r["truth"], r["written"], "no geometry", clef)
            continue
        sp = (ln[-1] - ln[0]) / 4.0
        cy = (box[1] + box[3]) / 2.0
        xs = list(range(int(box[0] - 1.6 * sp), int(box[0] - 0.3 * sp))) + list(range(int(box[2] + 0.3 * sp), int(box[2] + 1.6 * sp)))
        loc = local_lines(img, ln, sp, xs)
        tp = truth_pos(r["truth"], clef)
        wp = truth_pos(r["written"], clef)
        rec_pos = i.get("pos")
        if loc is None:
            print("%-12s %-3s beat %-4g truth %-5s(%d) written %-5s(%d) record %.2f  local lines not found" % (
                r["staff"], r["bar"], r["onset"], r["truth"], tp, r["written"], wp, rec_pos or -99))
            continue
        hs = (loc[-1] - loc[0]) / 8.0
        box_local = (cy - loc[0]) / hs
        ink = i.get("ink")
        ink_local = (((ink[1] + ink[3]) / 2.0) - loc[0]) / hs if ink else None
        staff_off = loc[0] - ln[0]
        if a.summary:
            if rec_pos is None or not (-1.5 <= rec_pos <= 9.5) or abs(wp - tp) > 1:
                continue
            k = (r["kind"] == "right", round(rec_pos) == tp, round(box_local) == tp)
            tally[k] += 1
            if k[1] != k[2]:
                print("%s %-12s %-3s beat %-4g truth %-5s written %-5s record %.2f local %.2f top %+.1f px" % (
                    "FLIP->right" if k[2] else "FLIP->WRONG", r["staff"], r["bar"], r["onset"], r["truth"], r["written"],
                    rec_pos, box_local, staff_off))
            continue
        verdict = ("TILT (local lines fix it)" if round(box_local) == tp and (rec_pos is None or round(rec_pos) != tp) else
                   "BOX off step" if round(box_local) != tp else "record ok?")
        print("%-12s %-3s beat %-4g truth %-5s(%3d) written %-5s(%3d) record %6.2f  box/local %6.2f  ink/local %s  "
              "local top line %+.1f px vs staff  -> %s" % (
                  r["staff"], r["bar"], r["onset"], r["truth"], tp, r["written"], wp, rec_pos if rec_pos is not None else -99,
                  box_local, "%.2f" % ink_local if ink_local is not None else "-", staff_off, verdict))

    if a.summary:
        print("(written right, record step right, local step right): count")
        for k, n in sorted(tally.items()):
            print("  ", k, n)


if __name__ == "__main__":
    main()
