"""ROADMAP 2.468 (read-only): what the exported file gets WRONG against Sean's answered bars, plain vs blue, and
right/wrong per guess label. Uses the 2.448 bar-truth scorer's matching (copied under bt/, one path fix) but keeps, for every
written note or rest, its blue flag and the guess labels on it.

  PYTHONPATH=. python3 benchmarks/truth-board-and-blue-2026-12/board.py --page litolff-p2 --read out/tb/litolff-p2 [--json OUT]

Method A (the scorer's): truth-driven, the bar is found by part + measure number, notes matched by onset + pitch.
Method B (control): written-note-driven, the bar is found by the written note's OWN glyph cell (rg key), the note judged by
onset + pitch + value against that bar's truth. A and B must agree per label, or the disagreement is listed.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


S = _load("bt_score", HERE / "bt" / "score.py")
F = S.F
BLUE = "#1F6FEB"
PLATE_OF = {"litolff": "984073", "brahms": "317803"}


def guesses(el):
    out = []
    for o in el.iter("other-notation"):
        t = o.text or ""
        if t.startswith("reengrave:guessed"):
            out.append(json.loads(t[len("reengrave:guessed"):].strip()))
    return out


def info_of(el):
    g = guesses(el)
    blue = el.get("color") == BLUE
    return dict(blue=blue or bool(g), rule=g[0]["rule"] if g else None, also=[x["rule"] for x in g[1:]],
                q=g[0].get("quantity") if g else None, chosen=(g[0].get("chosen") or {}).get("value") if g else None,
                rg=el.get("rg"), g0=g[0] if g else None)


def program_events(m):
    """fill.program_events plus, on each pitch / rest, its blue flag, guess labels and rg key."""
    voices = {}
    for el in m:
        if el.tag != "note" or el.get("print-object") == "no":
            continue
        v = el.findtext("voice") or "1"
        inf = info_of(el)
        r = el.find("rest")
        if r is not None:
            whole = r.get("measure") == "yes"
            voices.setdefault(v, []).append(dict(rest=True, whole=whole, pitches=[], info=inf,
                                                 dur_q=None if whole else F._type_q(el.findtext("type") or "", len(el.findall("dot"))),
                                                 type=el.findtext("type"), dots=len(el.findall("dot")), tie=False, trem=False))
            continue
        p = el.find("pitch")
        if p is None:
            continue
        pit = dict(step=p.findtext("step"), octave=int(p.findtext("octave")), alter=int(float(p.findtext("alter") or 0)),
                   natural=False, info=inf, acc=el.findtext("accidental"))
        tie = any(t.get("type") == "start" for t in el.findall("tie"))
        if el.find("chord") is not None and voices.get(v):
            voices[v][-1]["pitches"].append(pit)
            voices[v][-1]["tie"] = voices[v][-1]["tie"] or tie
            continue
        voices.setdefault(v, []).append(dict(rest=False, whole=False, pitches=[pit],
                                             dur_q=F._type_q(el.findtext("type") or "", len(el.findall("dot"))),
                                             type=el.findtext("type"), dots=len(el.findall("dot")), tie=tie, trem=False))
    return [voices[k] for k in sorted(voices)]


def items(voices):
    notes, rests = [], []
    seen_n, seen_r = set(), set()
    for v in voices:
        for t, e in zip(F.onsets(v), v):
            t = round(t, 4)
            if e["rest"] and e.get("hidden"):
                continue
            if e["rest"]:
                r = (t, "bar" if e["whole"] else e["dur_q"])
                if r not in seen_r:
                    seen_r.add(r)
                    rests.append(r + (e.get("info") or {},))
                continue
            for p in e["pitches"]:
                nm = F.pname(p["step"], p["octave"], p["alter"])
                k = (t, nm, e["dur_q"])
                if k in seen_n:
                    continue
                seen_n.add(k)
                notes.append((t, nm, e["dur_q"], F.ptied(p, e), e.get("trem", False), p.get("info") or {}, p.get("acc")))
    return notes, rests


def score_bar(truth, got, place, string_staff, recs):
    """The scorer's `score_bar` (bt/score.py), unchanged in its matching, but every outcome is appended to `recs` with the written
    mark's info (None where nothing is written)."""
    tn, tr = S.items(truth)
    longest = {}
    for (t, p, q, *_r) in tn:
        longest[t] = max(longest.get(t, 0), q)
    gn, gr = items(got)
    gn_left, gr_left = list(gn), list(gr)

    def rec(kind, outcome, info, t, what=""):
        recs.append(dict(kind=kind, outcome=outcome, info=info, place=place, t=t, what=what))

    for (t, p, q, tie, sl, _) in tn:
        same = [g for g in gn_left if g[0] == t and g[1] == p]
        if same:
            g = same[0]
            gn_left.remove(g)
            chord_ok = string_staff and q < g[2] == longest.get(t)
            rec("pitch", "right", g[5], t, p)
            rec("value", "right" if (g[2] == q or chord_ok) else "wrong", g[5], t, "%s truth %g written %g" % (p, q, g[2]))
            if tie or g[3]:
                rec("tie", "right" if tie == g[3] else "wrong", g[5], t, p)
            if sl:
                rec("slash", "right" if g[4] else "unread", g[5], t, p)
            continue
        other = [g for g in gn_left if g[0] == t]
        if other:
            g = other[0]
            gn_left.remove(g)
            rec("pitch", "wrong", g[5], t, "truth %s written %s" % (p, g[1]))
            rec("value", "right" if g[2] == q else "wrong", g[5], t, "%s" % p)
        else:
            rest_there = [r for r in gr_left if r[0] == t]
            if rest_there:
                r_ = rest_there[0]
                gr_left.remove(r_)
                rec("pitch", "wrong", r_[2], t, "truth %s written a rest" % p)
            else:
                rec("pitch", "unread", None, t, p)
                rec("value", "unread", None, t, p)
        if tie:
            rec("tie", "unread", None, t, p)
        if sl:
            rec("slash", "unread", None, t, p)
    for (t, q) in tr:
        same = [r for r in gr_left if r[0] == t]
        if same:
            r = same[0]
            gr_left.remove(r)
            rec("rest", "right" if r[1] == q else "wrong", r[2], t, "truth %s written %s" % (q, r[1]))
            continue
        note_there = [g for g in gn_left if g[0] == t]
        if note_there:
            for g in note_there:
                gn_left.remove(g)
            rec("rest", "wrong", note_there[0][5], t, "truth a rest, written %s" % "+".join(g[1] for g in note_there))
        else:
            rec("rest", "unread", None, t, "")
    for g in gn_left:
        rec("extra", "wrong", g[5], g[0], g[1])
    for r in gr_left:
        rec("extra", "wrong", r[2], r[0], "rest")


def method_b(truth_bars, got_bar, string_staff):
    """Written-note-driven: each written note / rest of the bar judged against the truth bar (onset + pitch [+ value])."""
    tn, tr = S.items(truth_bars)
    longest = {}
    for (t, p, q, *_r) in tn:
        longest[t] = max(longest.get(t, 0), q)
    gn, gr = items(got_bar)
    out = []
    for (t, p, q, tie, sl, info, acc) in gn:
        m = [x for x in tn if x[0] == t and x[1] == p]
        if not m:
            out.append((info, "pitch_wrong", t, p))
            continue
        ok_v = m[0][2] == q or (string_staff and m[0][2] < q == longest.get(t))
        out.append((info, "right" if (ok_v or m[0][2] == q) else "value_wrong", t, p))
    for (t, q, info) in gr:
        m = [x for x in tr if x[0] == t]
        out.append((info, "right" if m and m[0][1] == q else "rest_wrong", t, "rest"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True, help="litolff-p2 | litolff-p3 | brahms-p1")
    ap.add_argument("--read", required=True)
    ap.add_argument("--sheet-dir")
    ap.add_argument("--json")
    a = ap.parse_args()
    plate, pg = a.page.split("-p")
    pg = int(pg)
    sheet = pathlib.Path(a.sheet_dir or REPO / "out" / "print" / "2448-bar-truth" / a.page)
    key = json.loads((sheet / "key.json").read_text())
    tiles = key["tiles"]
    ed = tiles[0]["edition"]
    truth = json.loads((REPO / "data/hand-truth/bars" / ed / ("%d.json" % pg)).read_text())["bars"]
    by_place = {(t["system"], t["staff"], t["cell"]): t for t in tiles}
    root = ET.parse(pathlib.Path(a.read) / ("%s-p%d.musicxml" % (plate, pg))).getroot()
    fam_f = pathlib.Path(a.read) / "family.json"
    fam = json.loads(fam_f.read_text()) if fam_f.exists() else {}
    recs, wrong_marks = [], []
    marks_out = defaultdict(Counter)
    part_marks = {}
    clef_judged = any(S.mark_kind(k) == "clef" for b_ in truth for k in S.canon([x for x, _ in F.parse_marks(b_.get("marks") or "")]))
    meas_cache = {}
    bar_of_cell = {}
    # method B: every written element by its own glyph cell
    for b in truth:
        pl = b["place"]
        t = by_place[(pl["system"], pl["staff"], pl["cell"])]
        tv = F.parse_bar(b["events"])
        xb = t.get("export_bar") or t["bar"]
        part = t["part"]
        mel = None
        for p_ in root.findall("part"):
            if p_.get("id") == part:
                for m in p_.findall("measure"):
                    if m.get("number") == str(xb):
                        mel = m
        got = program_events(mel) if mel is not None else []
        place = "%s bar %s" % (t["staff_name"], t["bar"])
        ss = S.is_string_staff(t["staff_name"])
        score_bar(tv, got, place, ss, recs)
        bar_of_cell[(pl["system"], pl["staff"], pl["cell"])] = (tv, ss, place)
        tm = S.canon([k for k, _ in F.parse_marks(b.get("marks") or "")])
        if "marks" in (b.get("kinds_complete") or []):
            if part not in part_marks:
                part_marks[part] = S.program_part_marks(root, part)
            S.score_marks(tm, part_marks[part].get(str(xb), []), place, marks_out, wrong_marks,
                          S.MARK_KINDS if clef_judged else tuple(k for k in S.MARK_KINDS if k != "clef"))
        meas_cache[(pl["system"], pl["staff"], pl["cell"])] = got
    # method B over every written element in a judged bar, by the glyph's own cell
    bres = []
    for root_p in root.findall("part"):
        for m in root_p.findall("measure"):
            for ev in program_events(m):
                pass
    # collect written elements per rg cell
    written = []
    for part_el in root.findall("part"):
        for m in part_el.findall("measure"):
            for v in program_events(m):
                for e in v:
                    if e["rest"]:
                        written.append((e["info"], None, part_el.get("id"), m.get("number")))
                    else:
                        for p in e["pitches"]:
                            written.append((p["info"], p, part_el.get("id"), m.get("number")))
    # method B per bar: a written element belongs to the truth bar named by ITS rg cell (page/sys/staff/cell)
    cell_of_rg = lambda rg: tuple(int(x) for x in rg.split("/")[2:5]) if (rg and int(rg.split("/")[1]) == pg) else None
    b_by_cell = defaultdict(list)
    for (cell, got) in meas_cache.items():
        pass
    # regroup: events whose rg cell is a judged cell, judged within that truth bar using their own onset in their written bar
    # (onset is only known inside the written bar, so B re-derives the written bar from the measure holding the rg)
    rg_bar = {}
    for part_el in root.findall("part"):
        for m in part_el.findall("measure"):
            for v in program_events(m):
                for e in v:
                    infos = [e["info"]] if e["rest"] else [p["info"] for p in e["pitches"]]
                    for inf in infos:
                        if inf.get("rg"):
                            rg_bar.setdefault(cell_of_rg(inf["rg"]), set()).add((part_el.get("id"), m.get("number")))
    b_out = []
    for cell, (tv, ss, place) in bar_of_cell.items():
        locs = rg_bar.get(cell, set())
        for (part, num) in locs:
            mel = [m for p_ in root.findall("part") if p_.get("id") == part for m in p_.findall("measure") if m.get("number") == num][0]
            got = program_events(mel)
            # keep only the elements whose own rg cell is this cell
            keep = []
            for v in got:
                nv = []
                for e in v:
                    if e["rest"]:
                        if cell_of_rg((e["info"] or {}).get("rg")) == cell:
                            nv.append(e)
                        else:
                            nv.append(dict(e, hidden=True, rest=True))
                    else:
                        ps = [p for p in e["pitches"] if cell_of_rg(p["info"].get("rg")) == cell]
                        nv.append(dict(e, pitches=ps) if ps else dict(e, rest=True, whole=False, hidden=True, pitches=[]))
                keep.append(nv)
            b_out += method_b(tv, keep, ss)
    res = dict(records=recs, marks={k: dict(v) for k, v in marks_out.items()}, wrong_marks=wrong_marks, method_b=[
        dict(info=i, res=r, t=t, what=w) for (i, r, t, w) in b_out], family=fam)
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(res, default=str))
    # printed board
    kinds = ("pitch", "value", "rest", "extra", "tie", "slash")
    print("%s: %d bars judged" % (a.page, len(truth)))
    for k in kinds:
        c = Counter()
        for r in recs:
            if r["kind"] == k:
                if r["outcome"] == "wrong":
                    c["wrong_blue" if (r["info"] or {}).get("blue") else "wrong_plain"] += 1
                else:
                    c[r["outcome"]] += 1
        print("  %-8s WRONG %3d (plain %3d, blue %3d)  unread %3d  right %4d" % (
            k, c["wrong_blue"] + c["wrong_plain"], c["wrong_plain"], c["wrong_blue"], c["unread"], c["right"]))
    for k in sorted(marks_out):
        c = marks_out[k]
        print("  %-14s WRONG %3d  unread %3d  right %4d" % (k, c["wrong"], c["unread"], c["right"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
