"""ROADMAP 2.569 step 4 -- the SIZE of the two-player page features on a whole movement. ONE plain-JSON streaming pass over a night record
(ijson, yajl2_c; never the project's record loader, never the record lock), keeping per notehead glyph its box, its decided stem direction,
its stem, whether it was kept as a notehead, the unison verdict, and per staff its instrument family; then the night's written file
(rank/<plate>.tag-all.musicxml, traced rg) says how each bar was written. No truth here: size, not right or wrong.

    python3 movement.py RECORD.json WRITTEN.musicxml OUT.json

Per wind / brass bar (staff family woodwind or brass by Q.INSTRUMENT):
    updown   heads on an up stem AND heads on a down stem (decided directions)
    lone     updown, and a head stands in a column with no head of the other direction (one player moves while the other rests or holds)
    onestem  one stem carries two heads or more (both players on one stem)
    unison   a head with a decided unison verdict
Written: plain / blue (a blue note or rest) / red (a red mark) / short / over (a written voice that does not come to the meter), voices written."""
import collections
import json
import re
import resource
import sys
import time
import xml.etree.ElementTree as ET

import ijson
from ijson.common import ObjectBuilder


def cell_of(sub):
    p = (sub or "").split("/")
    if len(p) >= 6 and p[0] == "glyph":
        try:
            return tuple(int(x) for x in p[1:5])
        except ValueError:
            return None
    return None


def stream(src):
    heads = {}            # glyph -> dict(x, y, w, cls)
    direc, stem, kept, unison = {}, {}, {}, set()
    family = {}
    t = time.time()
    b = None
    depth = 0
    arr = None
    n = 0
    with open(src, "rb") as f:
        for prefix, ev, val in ijson.parse(f):
            if b is None:
                if ev == "start_map" and (prefix == "record.observations.item" or prefix == "record.verdicts.item"):
                    b = ObjectBuilder()
                    b.event(ev, val)
                    depth = 1
                    arr = prefix.split(".")[1]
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
            n += 1
            q = o.get("quantity")
            s = o.get("subject") or ""
            if arr == "observations":
                if q == "glyph_box" and s.startswith("glyph/"):
                    v = o.get("value")
                    cls = v[0] if isinstance(v, list) and v else ""
                    if str(cls).startswith("notehead"):
                        d = o.get("detail") or {}
                        bb = d.get("bbox_page_px")
                        if bb:
                            heads[s] = (float(bb[0] + bb[2]) / 2, float(bb[1] + bb[3]) / 2, float(bb[2] - bb[0]))
                continue
            if q == "stem_direction" and o.get("outcome") == "decided":
                direc[s] = o.get("value")
            elif q == "head_stem" and o.get("outcome") == "decided":
                stem[s] = str(o.get("value"))
            elif q == "notehead_is_not_a_notehead" and o.get("outcome") == "decided":
                kept[s] = (o.get("value") is False)
            elif q == "unison_voices" and o.get("outcome") == "decided":
                unison.add(s)
            elif q == "instrument" and o.get("outcome") == "decided" and isinstance(o.get("value"), dict):
                family[s] = o["value"].get("family")
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    print("streamed %d rows in %.0fs, heads %d, peak_rss_gb=%.2f" % (n, time.time() - t, len(heads), rss), flush=True)
    return heads, direc, stem, kept, unison, family


def features(heads, direc, stem, kept, unison, family):
    by_cell = collections.defaultdict(list)
    for g, (x, y, w) in heads.items():
        if not kept.get(g):
            continue
        c = cell_of(g)
        if c:
            by_cell[c].append((g, x, y, w))
    out = {}
    for c, hs in by_cell.items():
        fam = family.get("staff/%d/%d/%d" % c[:3])
        if fam not in ("woodwind", "brass"):
            continue
        ups = [h for h in hs if direc.get(h[0]) == "up"]
        downs = [h for h in hs if direc.get(h[0]) == "down"]
        updown = bool(ups) and bool(downs)
        lone = False
        if updown:
            for h in ups + downs:
                other = downs if direc.get(h[0]) == "up" else ups
                if not any(abs(h[1] - o[1]) <= max(h[3], o[3]) for o in other):
                    lone = True
                    break
        sc = collections.Counter(stem[h[0]] for h in hs if stem.get(h[0]))
        onestem = any(v >= 2 for v in sc.values())
        uni = any(h[0] in unison for h in hs)
        out[c] = dict(family=fam, heads=len(hs), updown=updown, lone=lone, onestem=onestem, unison=uni)
    return out


TYPES = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125, "64th": 0.0625, "breve": 8.0}


def written(xml):
    """cell -> dict(status, voices) for every measure whose notes carry one cell (rg)."""
    root = ET.parse(xml).getroot()
    out = {}
    for part in root.findall("part"):
        div = None
        beats = None
        for m in part.findall("measure"):
            a = m.find("attributes")
            if a is not None:
                if a.find("divisions") is not None:
                    div = int(a.findtext("divisions"))
                tm = a.find("time")
                if tm is not None and tm.findtext("beats") and tm.findtext("beat-type"):
                    try:
                        beats = float(tm.findtext("beats")) * 4.0 / float(tm.findtext("beat-type"))
                    except ValueError:
                        beats = None
            cells = collections.Counter()
            vt = collections.Counter()
            blue = red = False
            for el in m:
                if el.tag == "note":
                    rg = el.get("rg") or ""
                    c = cell_of(rg)
                    if c:
                        cells[c] += 1
                    if (el.get("color") or "").upper() == "#1F6FEB" or any((x.get("color") or "").upper() == "#1F6FEB" for x in el.iter()):
                        blue = True
                    if (el.get("color") or "").upper() == "#D00000":
                        red = True
                    if el.find("chord") is None and el.findtext("duration") and div:
                        vt[el.findtext("voice") or "1"] += float(el.findtext("duration")) / div
                elif el.tag == "forward" and el.findtext("duration") and div:
                    vt[el.findtext("voice") or "1"] += float(el.findtext("duration")) / div
                elif el.tag == "direction":
                    for w in el.iter("words"):
                        if (w.get("color") or "").upper() == "#D00000":
                            red = True
            if not cells:
                continue
            c = cells.most_common(1)[0][0]
            short = over = False
            if beats:
                for v, d in vt.items():
                    if d < beats - 1e-6:
                        short = True
                    if d > beats + 1e-6:
                        over = True
            status = "red" if red else ("over" if over else ("short" if short else ("blue" if blue else "plain")))
            out[c] = dict(status=status, voices=len(vt))
    return out


def main(src, xml, out):
    F = features(*stream(src))
    W = written(xml)
    rows = {"%d/%d/%d/%d" % c: dict(f, **(W.get(c) or dict(status="not written", voices=0))) for c, f in F.items()}
    json.dump(rows, open(out, "w"))
    tab = collections.Counter()
    for r in rows.values():
        kind = ("lone" if r["lone"] else "updown_same_columns") if r["updown"] else ("onestem" if r["onestem"] else "neither")
        tab[(kind, r["status"])] += 1
        if r["unison"]:
            tab[("unison_any", r["status"])] += 1
    kinds = sorted({k for k, _ in tab})
    sts = ["plain", "blue", "short", "over", "red", "not written"]
    print("wind/brass bars with heads: %d" % len(rows))
    for k in kinds:
        n = sum(tab[(k, s)] for s in sts)
        print("  %-22s n=%5d  " % (k, n) + "  ".join("%s %d (%.0f%%)" % (s, tab[(k, s)], 100.0 * tab[(k, s)] / n) for s in sts if tab[(k, s)]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
