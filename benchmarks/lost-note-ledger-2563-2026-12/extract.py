"""ROADMAP 2.563 -- ONE plain-JSON streaming pass over a page record (read-only; never the project's record loader), keeping a
small extract of the listed pages: every glyph box, staff lines, cell boxes, staff positions, page claims and strokes, every
observation that carries a page box, and EVERY verdict and abstention on those pages in a compact form (quantity, outcome,
value, decider, reason, margin, supersedes, a short detail).

    python3 extract.py RECORD.json OUT.pkl 2,3
"""
import collections
import pickle
import resource
import sys
import time
from decimal import Decimal

import ijson

PAGED = ("glyph", "cell", "staff", "system", "mark", "page", "mg", "measure")


def page_of(subject):
    p = (subject or "").split("/")
    if len(p) >= 2 and p[0] in PAGED and p[1].lstrip("-").isdigit():
        return int(p[1])
    return None


def plain(x):
    if isinstance(x, Decimal):
        return float(x)
    if isinstance(x, list):
        return [plain(v) for v in x]
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    return x


def short(x, n):
    s = repr(plain(x))
    return s if len(s) <= n else s[:n] + "..."


KEEP_OBS = {"glyph_box", "glyph_conf", "staff_lines", "staff_spacing", "cell_box", "cell_staff_space", "notehead_staff_position",
            "claimed_area", "page_stroke", "stem", "staff_extent", "notehead_class", "rest", "rest_position", "flag", "barline_column",
            "head_stem_reach", "stem_tip_ink", "beam_stroke"}


def main(src, out, pages):
    keep = set(pages)
    t = time.time()
    obs = collections.defaultdict(list)     # quantity -> rows (plain)
    boxed = []                              # any other observation with a page box: (subject, quantity, box, value)
    vs = []
    ab = []
    from ijson.common import ObjectBuilder
    stores = {"verdicts": vs, "abstentions": ab}
    b = None
    depth = 0
    arr = None
    with open(src, "rb") as f:
        for prefix, ev, val in ijson.parse(f):
            if b is None:
                parts = prefix.split(".")
                if ev == "start_map" and len(parts) == 3 and parts[0] == "record" and parts[2] == "item" and \
                        parts[1] in ("observations", "verdicts", "abstentions"):
                    b = ObjectBuilder()
                    b.event(ev, val)
                    depth = 1
                    arr = parts[1]
                continue
            b.event(ev, val)
            if ev in ("start_map", "start_array"):
                depth += 1
            elif ev in ("end_map", "end_array"):
                depth -= 1
            if depth:
                continue
            o = b.value
            b = None
            pg = page_of(o.get("subject"))
            if pg not in keep:
                continue
            q = o.get("quantity")
            if arr == "observations":
                if q in KEEP_OBS:
                    o.pop("basis", None)
                    o.pop("correlated", None)
                    obs[q].append(plain(o))
                else:
                    d = o.get("detail") or {}
                    bb = d.get("bbox_page_px") if isinstance(d, dict) else None
                    if bb:
                        boxed.append((o["subject"], q, plain(bb), short(o.get("value"), 80), o.get("id")))
                continue
            d = o.get("detail") or {}
            row = dict(id=o.get("id"), subject=o["subject"], quantity=q, outcome=o.get("outcome"), value=short(o.get("value"), 160),
                       decider=o.get("decider") or o.get("reader"), reason=o.get("reason"),
                       margin=plain(o.get("margin")), supersedes=o.get("supersedes"),
                       candidates=short(o.get("candidates"), 120), detail=short(d, 400),
                       box=plain(d.get("bbox_page_px") or d.get("box")) if isinstance(d, dict) else None)
            stores[arr].append(row)
    pickle.dump(dict(obs=dict(obs), boxed=boxed, verdicts=vs, abstentions=ab, src=src, pages=sorted(keep)), open(out, "wb"))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    print("done %.0fs obs=%s boxed=%d verdicts=%d abstentions=%d peak_rss_gb=%.2f" % (
        time.time() - t, {k: len(v) for k, v in obs.items()}, len(boxed), len(vs), len(ab), rss), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")])
