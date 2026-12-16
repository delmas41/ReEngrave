"""ROADMAP 2.571 -- shared loaders for the never-boxed trace. Read-only: the 2.563 ledger, the 2.563 page extracts (one plain-JSON
streaming pass each, made by 2.563's `extract.py`), and the page rasters the pipeline read. Nothing here changes the pipeline."""
import ast
import collections
import json
import pathlib
import pickle

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCR = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad")
OUT = SCR / "2571"
LEDGER = ROOT / "benchmarks/lost-note-ledger-2563-2026-12/ledger.json"
X = {"litolff": SCR / "2563/lit_x.pkl", "brahms": SCR / "2563/bra_x.pkl"}
PDF = {"litolff": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/"
                  "beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/"
                 "brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
#: production weights the records name (weight_routing: scanned -> default scan-tuned weights), read only
WEIGHTS = "/Users/seanjohnson/Desktop/ReEngrave/tools/omr/training/data/weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt"
RESCUE_READERS = ("yolo_rescue_lowconf", "yolo_rescue_stem_head", "yolo_detector_view", "yolo_second_hollow")
#: boxes that span marks (a line or curve), never "a box on this mark" even when their rectangle covers it
SPANNING = ("slur", "tie", "beam", "dynamicCrescendo", "dynamicDiminuendo", "hairpin", "ledger", "ottava", "tuplet", "bracket", "brace",
            "barline", "stem", "staff", "repeat", "volta")


def fam(cls):
    c = str(cls)
    if c.startswith("notehead"):
        return "head"
    if c.startswith("rest"):
        return "rest"
    if any(c.lower().startswith(s.lower()) for s in SPANNING):
        return "span"
    return "other"


def parse(s):
    if isinstance(s, dict):
        return s
    try:
        return ast.literal_eval(s) if s and s != "None" else {}
    except Exception:  # noqa: BLE001
        try:
            return json.loads(s)
        except Exception:  # noqa: BLE001
            return {}


class Plate:
    def __init__(self, name):
        self.name = name
        D = pickle.load(open(X[name], "rb"))
        o = D["obs"]
        self.lines = {r["subject"]: [float(v) for v in r["value"]] for r in o["staff_lines"]}
        self.sp = {r["subject"]: float(r["value"]) for r in o["staff_spacing"]}
        self.cellbox = {r["subject"]: [float(v) for v in r["value"]] for r in o["cell_box"]}
        self.boxes = []   # every glyph box with a page box
        for r in o["glyph_box"]:
            d = r.get("detail") or {}
            bb = d.get("bbox_page_px")
            if not bb:
                continue
            self.boxes.append(dict(subj=r["subject"], reader=r["reader"], cls=r["value"][0], conf=float(r.get("score") or 0),
                                   box=[float(v) for v in bb], canon=list(r["value"][1:5]), source=d.get("source"), detail=d))
        self.by_subj = {b["subj"]: b for b in self.boxes}
        # final verdicts per glyph (the last of a supersede chain)
        sup = {v.get("supersedes") for v in D["verdicts"] if v.get("supersedes")}
        self.verdicts = collections.defaultdict(list)
        for v in D["verdicts"]:
            if v["id"] in sup:
                continue
            self.verdicts[v["subject"]].append(v)
        self.abst = D["abstentions"]
        self.stems = o.get("stem", [])
        self.claims = o.get("claimed_area", [])
        self.pages = D["pages"]

    def refused(self, subj):
        """the refusal reason of a head/rest box, or None if no refusal verdict holds it"""
        for v in self.verdicts.get(subj, ()):
            if v["quantity"] in ("notehead_is_not_a_notehead", "rest_is_not_a_rest") and v.get("outcome") == "decided" \
                    and str(v.get("value")) in ("True", "true"):
                return v.get("reason")
        return None


_RAS = {}


def raster(plate, page):
    k = (plate, page)
    if k not in _RAS:
        _RAS[k] = np.load(SCR / ("rgb_%s_%d.npy" % (plate, page)))
    return _RAS[k]


def ink_pixels(plate, page, box):
    a = raster(plate, page)
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    return a[max(0, y0):y1 + 1, max(0, x0):x1 + 1].mean(axis=2) < 140


def cover(box, ink_box, plate=None, page=None):
    """share of the mark's ink pixels (inside its ink box) that the box covers; area share if no raster"""
    ix0, iy0, ix1, iy1 = ink_box
    bx0, by0, bx1, by1 = box
    if plate is not None:
        m = ink_pixels(plate, page, ink_box)
        if m.sum() == 0:
            return 0.0
        ys, xs = np.nonzero(m)
        xs = xs + int(round(ix0))
        ys = ys + int(round(iy0))
        inside = (xs >= bx0) & (xs <= bx1) & (ys >= by0) & (ys <= by1)
        return float(inside.mean())
    w = max(0.0, min(ix1, bx1) - max(ix0, bx0))
    h = max(0.0, min(iy1, by1) - max(iy0, by0))
    return w * h / max(1.0, (ix1 - ix0) * (iy1 - iy0))


def ledger():
    return json.load(open(LEDGER))


def staff_key(r):
    return "staff/%d/%d/%d" % (r["page"], r["system"], r["staff"])


def cell_key(r):
    return "cell/%d/%d/%d/%d" % (r["page"], r["system"], r["staff"], r["cell"])
