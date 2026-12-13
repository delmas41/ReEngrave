"""ROADMAP 2.454 -- where is a LOST CHORD MEMBER lost? For each unread truth pitch whose chord partner WAS written at the same
onset: every notehead box the record holds at the partner's x (within 1.5 staff spaces), its position, the pitch that position
names, and the verdicts that stopped it (or that it was written). No box at the truth step = lost at GATHER (never boxed).

    PYTHONPATH=. python3 benchmarks/litolff-pitch-by-cause-2026-12/lost.py --read DIR --page 2 --record FILE [--key DIR]
"""
import argparse
import importlib.util
import json
import pathlib
import re
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("bt_census", str(HERE / "census.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

N = "CDEFGAB"
TOP = {"treble": ("F", 5), "bass": ("A", 3), "alto": ("G", 4), "tenor": ("E", 4)}
STOP = ("notehead_is_not_a_notehead", "notehead_is_a_duplicate_box", "glyph_owner", "notehead_is_a_whole_rest", "pitch",
        "notehead_position", "rest_is_not_a_rest", "duration", "unison_voices")


def di(p):
    m = re.match(r"([A-G])[#bn]*(-?\d)", p)
    return int(m.group(2)) * 7 + N.index(m.group(1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--read", required=True)
    ap.add_argument("--page", type=int, required=True)
    ap.add_argument("--record", required=True)
    ap.add_argument("--key")
    a = ap.parse_args()
    rd = pathlib.Path(a.read)
    rows = [r for r in json.loads((rd / ("census-p%d.json" % a.page)).read_text()) if r["kind"] == "unread"]
    key = json.loads(((pathlib.Path(a.key) if a.key else HERE / ("key-p%d" % a.page)) / "key.json").read_text())
    tiles = {(t["system"], t["staff"], t["cell"]): t for t in key["tiles"]}
    root = ET.parse(rd / ("litolff-p%d.musicxml" % a.page)).getroot()
    rec = json.loads(pathlib.Path(a.record).read_text())
    written = set()
    for n in root.iter("note"):
        if n.get("rg"):
            written.add(n.get("rg"))
    boxes, pos, sp, clefs = {}, {}, {}, {}
    for o in rec["observations"]:
        s, q = o["subject"], o["quantity"]
        if q == "glyph_box" and s.startswith("glyph/%d/" % a.page):
            boxes[s] = (o["value"][0], (o.get("detail") or {}).get("bbox_page_px"))
        elif q == "notehead_staff_position":
            pos[s] = o["value"]
        elif q == "staff_spacing":
            sp[s] = o["value"]
    verd = {}
    for v in rec["verdicts"]:
        if v["subject"] in boxes and v["quantity"] in STOP:
            verd.setdefault(v["subject"], []).append(v)
        if v["quantity"] == "clef" and v.get("value"):
            clefs[v["subject"]] = v["value"]
    for r in rows:
        t = tiles[(r["system"], r["staff_idx"], r["cell"])]
        m = C.S.program_measure(root, t["part"], t.get("export_bar") or t["bar"])
        got = C.program_notes(m) if m is not None else []
        partners = [g for g in got if g[0] == r["onset"] and g[1] != "REST" and g[3]]
        if not partners:
            continue
        st = "staff/%d/%d/%d" % (a.page, r["system"], r["staff_idx"])
        clef = clefs.get(st)
        hs = sp.get(st, 15.75) / 2.0
        s, o = TOP.get(clef, ("F", 5))
        tp = (o * 7 + N.index(s)) - di(r["truth"])
        px = [boxes[g[3]][1] for g in partners if g[3] in boxes]
        if not px:
            continue
        cx = sum((b[0] + b[2]) / 2 for b in px) / len(px)
        cell = "glyph/%d/%d/%d/%d/" % (a.page, r["system"], r["staff_idx"], r["cell"])
        near = []
        for g, (cls, b) in boxes.items():
            if not g.startswith(cell) or not cls.startswith("notehead") or not b:
                continue
            if abs((b[0] + b[2]) / 2 - cx) > 3 * hs:
                continue
            near.append(g)
        print("%-12s bar %-3s beat %-4g truth %-5s (step %d, %s)  written partner(s): %s" % (
            r["staff"], r["bar"], r["onset"], r["truth"], tp, clef, ", ".join("%s %s" % (g[1], g[3]) for g in partners)))
        for g in sorted(near, key=lambda g: pos.get(g, 99)):
            cls, b = boxes[g]
            vs = verd.get(g, [])
            stop = [v for v in vs if v["quantity"] != "pitch" and (
                (v["quantity"] == "notehead_is_not_a_notehead" and v["value"] is True) or
                (v["quantity"] == "notehead_is_a_duplicate_box" and v["value"] is True) or
                (v["quantity"] == "notehead_is_a_whole_rest" and v["value"] is True))]
            pv = [v for v in vs if v["quantity"] == "pitch"]
            print("     %-20s %-22s pos %6s  %s  pitch %s  %s" % (
                g, cls, "%.2f" % pos[g] if g in pos else "-", "WRITTEN" if g in written else "not written",
                pv[-1]["value"] if pv else "-",
                "; ".join("%s=%s (%s)" % (v["quantity"], v["value"], v.get("reason")) for v in stop)))


if __name__ == "__main__":
    main()
