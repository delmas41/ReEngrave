"""ROADMAP 2.454 -- every WRONG and UNREAD pitch on a Litolff page against Sean's bar truth, with the written note's glyph and
its verdict chain (position row, far-head position, clef, pitch, accidental, owner), so each can be caused from the print.

    PYTHONPATH=. python3 benchmarks/litolff-pitch-by-cause-2026-12/census.py --read DIR --page 2 [--out FILE.json]

Matching is score.py's own (staff, written bar, onset, pitch; a2 unisons once); a pitch is WRONG where another pitch or a rest
was written at the truth note's onset, UNREAD where nothing was. Only bars Sean answered (truth/<page>.json) are counted.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import xml.etree.ElementTree as ET
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, str(HERE / file))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


F = _load("bt_fill", "fill.py")
S = _load("bt_score", "score.py")


def program_notes(m: ET.Element):
    """(onset, pitch name, dur_q, rg, voice, accidental text) for every written note; (onset, 'REST', dur, rg, voice) for rests."""
    out = []
    voices = defaultdict(list)
    for el in m:
        if el.tag != "note" or el.get("print-object") == "no":
            continue
        voices[el.findtext("voice") or "1"].append(el)
    for v, els in sorted(voices.items()):
        t = 0.0
        last_t = 0.0
        for el in els:
            dots = len(el.findall("dot"))
            r = el.find("rest")
            if r is not None:
                whole = r.get("measure") == "yes"
                q = None if whole else F._type_q(el.findtext("type") or "", dots)
                out.append((round(t, 4), "REST", q, el.get("rg"), v, None, el.find("notations") is not None))
                t += q or 0.0
                continue
            p = el.find("pitch")
            if p is None:
                continue
            q = F._type_q(el.findtext("type") or "", dots)
            name = F.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0)))
            if el.find("chord") is not None:
                out.append((round(last_t, 4), name, q, el.get("rg"), v, el.findtext("accidental"), el.get("color")))
                continue
            last_t = t
            out.append((round(t, 4), name, q, el.get("rg"), v, el.findtext("accidental"), el.get("color")))
            t += q
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--read", required=True)
    ap.add_argument("--page", type=int, default=2)
    ap.add_argument("--plate", default="litolff")
    ap.add_argument("--out")
    ap.add_argument("--all", action="store_true", help="also write the RIGHT pitches (kind right), for never-cases")
    ap.add_argument("--key", help="key dir (default key-p<page>)")
    a = ap.parse_args()
    key = json.loads(((pathlib.Path(a.key) if a.key else HERE / ("key-p%d" % a.page)) / "key.json").read_text())
    tiles = {(t["system"], t["staff"], t["cell"]): t for t in key["tiles"]}
    truth = json.loads((HERE / "truth" / ("%d.json" % a.page)).read_text())["bars"]
    root = ET.parse(pathlib.Path(a.read) / ("%s-p%d.musicxml" % (a.plate, a.page))).getroot()
    rows = []
    rights = []
    for b in truth:
        pl = b["place"]
        t = tiles[(pl["system"], pl["staff"], pl["cell"])]
        xb = t.get("export_bar") or t["bar"]
        m = S.program_measure(root, t["part"], xb)
        got = program_notes(m) if m is not None else []
        tv = F.parse_bar(b["events"])
        tn, _tr = S.items(tv)
        left = [g for g in got if g[1] != "REST"]
        rests = [g for g in got if g[1] == "REST"]
        # pass 1: same onset + same pitch (score.py matches the right ones first, in truth order -- here all rights first)
        unmatched = []
        for (on, p, q, tie, sl, _b) in tn:
            same = [g for g in left if g[0] == on and g[1] == p]
            if same:
                left.remove(same[0])
                if a.all:
                    rights.append(dict(page=a.page, staff=t["staff_name"], staff_idx=pl["staff"], system=pl["system"],
                                       cell=pl["cell"], bar=t["bar"], onset=on, truth=p, kind="right", written=p,
                                       rg=same[0][3], truth_bar=b["events"], written_bar=""))
            else:
                unmatched.append((on, p, q))
        for (on, p, q) in unmatched:
            other = [g for g in left if g[0] == on]
            row = dict(page=a.page, staff=t["staff_name"], staff_idx=pl["staff"], system=pl["system"], cell=pl["cell"],
                       bar=t["bar"], onset=on, truth=p, truth_q=q, truth_bar=b["events"],
                       written_bar=" ".join("%s@%g%s" % (g[1], g[0], "" if g[2] is None else "/%g" % g[2]) for g in got))
            if other:
                g = other[0]
                left.remove(g)
                row.update(kind="wrong", written=g[1], written_q=g[2], rg=g[3], voice=g[4], acc=g[5], color=g[6])
            else:
                rr = [g for g in rests if g[0] == on]
                if rr:
                    rests.remove(rr[0])
                    row.update(kind="wrong", written="REST", rg=rr[0][3])
                else:
                    row.update(kind="unread", written=None)
            rows.append(row)
    n_w = sum(r["kind"] == "wrong" for r in rows)
    n_u = sum(r["kind"] == "unread" for r in rows)
    print("page %d: %d wrong, %d unread" % (a.page, n_w, n_u))
    for r in rows:
        print("%-8s %-12s bar %-3s beat %-5g truth %-5s written %-6s %s  | truth: %s | written: %s" % (
            r["kind"], r["staff"], r["bar"], r["onset"], r["truth"], r.get("written") or "-", r.get("rg") or "",
            r["truth_bar"], r["written_bar"]))
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(rows + rights, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
