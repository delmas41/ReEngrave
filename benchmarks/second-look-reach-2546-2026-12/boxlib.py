"""2.546 step 3: the BOX level. BASE against each shifted arm, from the extracted pickles (STAGED GATHER rows, no page read).
    python3 boxes.py PKLDIR > boxes.json   (summary printed to stderr)
A box is matched by place and overlap on the page, never by id: both boxes inflated by INFL px (the crop moved by at most 2 px) then IoU."""
import json, pickle, sys, pathlib, collections, random
import numpy as np
INFL = 1.5
IOU = 0.3
PLATES = {"litolff": ["xp1", "xm1", "xp2"], "brahms": ["xp1", "xm1", "xp2"]}
UNMATCHABLE = {"staff", "brace"}

def fam(b):
    c, cat = b["cls"], b["cat"]
    if cat == "structural":
        return {"ledgerLine": "ledger", "slur": "arc", "tie": "arc", "beam": "beam", "augmentationDot": "dot", "staff": "staff", "brace": "staff"}.get(c, "structural")
    if cat == "ornament":
        return {"arpeggiato": "arpeggiato", "fermataAbove": "fermata"}.get(c, "articulation" if c.startswith("artic") else "ornament")
    if cat in ("stem", "flag"):
        return "stem/flag"
    return cat or "other"

def page_of(b):
    return int(b["subject"].split("/")[1])

def arr(bs):
    return np.array([b["box"] for b in bs], dtype=float).reshape(-1, 4)

def iou_matrix(A, B, infl=INFL):
    A = A + np.array([-infl, -infl, infl, infl]); B = B + np.array([-infl, -infl, infl, infl])
    x0 = np.maximum(A[:, None, 0], B[None, :, 0]); y0 = np.maximum(A[:, None, 1], B[None, :, 1])
    x1 = np.minimum(A[:, None, 2], B[None, :, 2]); y1 = np.minimum(A[:, None, 3], B[None, :, 3])
    inter = np.clip(x1 - x0, 0, None) * np.clip(y1 - y0, 0, None)
    aa = ((A[:, 2] - A[:, 0]) * (A[:, 3] - A[:, 1]))[:, None]; ab = ((B[:, 2] - B[:, 0]) * (B[:, 3] - B[:, 1]))[None, :]
    return inter / (aa + ab - inter + 1e-9), inter / aa  # IoU, share of A inside B

def classify(A_boxes, B_boxes, shift=0.0):
    """For each box of A (arm), what is there in B (BASE): same / relabel / inside / new."""
    out = [None] * len(A_boxes)
    pages = sorted(set(page_of(b) for b in A_boxes))
    for p in pages:
        ia = [i for i, b in enumerate(A_boxes) if page_of(b) == p]
        jb = [j for j, b in enumerate(B_boxes) if page_of(b) == p]
        if not ia:
            continue
        A = arr([A_boxes[i] for i in ia]) + np.array([shift, 0, shift, 0])
        if not jb:
            for i in ia: out[i] = ("new", None)
            continue
        B = arr([B_boxes[j] for j in jb])
        I, inside = iou_matrix(A, B)
        for r, i in enumerate(ia):
            a = A_boxes[i]
            same = other = None
            best_same = 0; best_other = 0; other_cls = None; in_cls = None; best_in = 0
            for c, j in enumerate(jb):
                b = B_boxes[j]
                v = I[r, c]
                if b["cls"] == a["cls"]:
                    if v > best_same: best_same = v
                elif b["cls"] not in UNMATCHABLE or a["cls"] in UNMATCHABLE:
                    if v > best_other: best_other, other_cls = v, b["cls"]
                if b["cls"] not in UNMATCHABLE and b["cls"] != a["cls"] and inside[r, c] >= 0.5 and inside[r, c] > best_in:
                    best_in, in_cls = inside[r, c], b["cls"]
            if best_same >= IOU: out[i] = ("same", None)
            elif best_other >= IOU: out[i] = ("relabel", other_cls)
            elif in_cls and a["cls"] not in UNMATCHABLE: out[i] = ("inside", in_cls)
            else: out[i] = ("new", None)
    return out

def cbin(c):
    for lo, hi, n in ((0.25, 0.30, "0.25-0.30"), (0.30, 0.40, "0.30-0.40"), (0.40, 0.50, "0.40-0.50"), (0.50, 0.70, "0.50-0.70"), (0.70, 9, "0.70+")):
        if lo <= c < hi: return n
    return "<0.25"

def ink_state(box, strokes):
    x0, y0, x1, y1 = box
    st = [s["state"] for s in strokes if s["box"] and x0 - 1 <= (s["box"][0] + s["box"][2]) / 2 <= x1 + 1 and y0 - 1 <= (s["box"][1] + s["box"][3]) / 2 <= y1 + 1
          and (s["box"][2] - s["box"][0]) < 3 * (x1 - x0 + 4) and (s["box"][3] - s["box"][1]) < 3 * (y1 - y0 + 4)]
    if not st: return "no_stroke"
    if all(s == "owned" for s in st): return "all_owned"
    if all(s == "unowned" for s in st): return "all_unowned"
    return "mixed"

