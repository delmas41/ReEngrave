"""ROADMAP 2.470 -- every tie and slur in Sean's answered bars, matched BY PLACE against the exported file.

    python3 benchmarks/arcs-from-truth-2026-12/census.py --bt BT_DIR --key KEY.json --truth BARS.json --xml FILE.musicxml \
        --json OUT.json

BT_DIR holds score.py + fill.py copied out of origin/claude/bar-truth-2448-e2cf67 (READ ONLY, `git show`); the place of a
bar, its part and its written bar number come from that run's sheet key (key.json). The population is FROM THE TRUTH:
  tie   a truth note tied on (staff, bar, onset, pitch). The file's note at that place: tied (right), written but not
        tied (missing; 'slur there' if a slur starts on it), not written at all or another pitch there (waits on a note).
        A file tie on a note the truth has untied is EXTRA.
  slur  truth slur-start / slur-stop (slur2-* = two slurs; arc-to-next / arc-from-prev = a slur leaving / entering)
        paired per staff in page order into arcs (start place, stop place). The file's slurs, paired by number, the same
        way. Matched by place (staff name, printed bar, onset in quarters): both ends = right; the start alone or the stop
        alone = wrong end; neither = missing ('tie there' when the file ties those notes). A file slur with an end on a
        judged bar that matches no truth arc = EXTRA. Slurs only on bars whose answer covers marks.
Places are onsets computed from written values: a wrong value earlier in the voice moves every later onset (same limit
as the 2.448 scorer); such cases come out as 'waits on a note'.
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import pathlib
import xml.etree.ElementTree as ET


def load_fill(bt):
    sp = importlib.util.spec_from_file_location("bt_fill", str(pathlib.Path(bt) / "fill.py"))
    F = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(F)
    return F


def file_notes(root):
    """part -> measure number -> list of notes: dict(onset q, pitch name, tie_start, tie_stop, slurs [(type, number)], rg)."""
    out = {}
    for p in root.findall("part"):
        pid = p.get("id")
        div = 1
        for m in p.findall("measure"):
            d_ = m.find("attributes/divisions")
            if d_ is not None:
                div = int(d_.text)
            t, last = 0, 0
            lst = out.setdefault(pid, {}).setdefault(m.get("number"), [])
            for el in m:
                if el.tag == "backup":
                    t -= int(el.findtext("duration") or 0)
                elif el.tag == "forward":
                    t += int(el.findtext("duration") or 0)
                elif el.tag == "note":
                    ch = el.find("chord") is not None
                    on = last if ch else t
                    pi = el.find("pitch")
                    if pi is not None and el.get("print-object") != "no":
                        alt = int(float(pi.findtext("alter") or 0))
                        name = "%s%s%d" % (pi.findtext("step"), {-2: "bb", -1: "b", 0: "", 1: "#", 2: "x"}[alt],
                                           int(pi.findtext("octave")))
                        lst.append(dict(onset=round(on / div, 4), pitch=name,
                                        tie_start=any(x.get("type") == "start" for x in el.findall("tie")),
                                        tie_stop=any(x.get("type") == "stop" for x in el.findall("tie")),
                                        slurs=[(s.get("type"), s.get("number") or "1") for s in el.findall("notations/slur")],
                                        rg=el.get("rg"), voice=el.findtext("voice"),
                                        color=(el.get("color") or (el.find("notehead").get("color") if el.find("notehead") is not None else None))))
                    if not ch:
                        last = t
                        t += int(el.findtext("duration") or 0)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bt", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--xml", required=True)
    ap.add_argument("--json")
    ap.add_argument("--export-bar-is-bar", action="store_true",
                    help="the read loaded the plate from its first page: the written bar number is the printed one")
    a = ap.parse_args()
    F = load_fill(a.bt)
    key = json.load(open(a.key))
    tiles = key["tiles"]
    if a.export_bar_is_bar:
        for t in tiles:
            t["export_bar"] = None
    # two staves of one name in a system (Brahms "Violin" I and II) are told apart by their order in the system
    names = collections.defaultdict(set)
    for t in tiles:
        names[(t["system"], t["staff_name"])].add(t["staff"])
    for t in tiles:
        same = sorted(names[(t["system"], t["staff_name"])])
        if len(same) > 1:
            t["staff_name"] = "%s %d" % (t["staff_name"], same.index(t["staff"]) + 1)
    by_place = {(t["system"], t["staff"], t["cell"]): t for t in tiles}
    truth = json.load(open(a.truth))["bars"]
    root = ET.parse(a.xml).getroot()
    fn = file_notes(root)
    # (part, export bar) -> (staff name, printed bar, tile)
    pb = {}
    for t in tiles:
        pb[(t["part"], str(t.get("export_bar") or t["bar"]))] = (t["staff_name"], int(t["bar"]), t)
    judged_marks, judged = set(), set()
    T_ties, T_slur_ev = [], []
    seen_tie = set()      # two voices on one head (a2) are one note on the page (the 2.448 scorer's rule)
    for b in truth:
        pl = b["place"]
        t = by_place[(pl["system"], pl["staff"], pl["cell"])]
        nm, bar = t["staff_name"], int(t["bar"])
        judged.add((nm, bar))
        tv = F.parse_bar(b["events"])
        for v in tv:
            for on, e in zip(F.onsets(v), v):
                if e["rest"]:
                    continue
                for p in e["pitches"]:
                    if F.ptied(p, e) and (nm, bar, round(on, 4), F.pname(p["step"], p["octave"], p["alter"])) not in seen_tie:
                        seen_tie.add((nm, bar, round(on, 4), F.pname(p["step"], p["octave"], p["alter"])))
                        T_ties.append(dict(staff=nm, bar=bar, onset=round(on, 4), pitch=F.pname(p["step"], p["octave"], p["alter"]),
                                           sys=pl["system"], st=pl["staff"], cell=pl["cell"], tile=t["n"]))
        if "marks" in (b.get("kinds_complete") or []):
            judged_marks.add((nm, bar))
            for k, on in F.parse_marks(b.get("marks") or ""):
                kl = k.lower()
                kinds = []
                if kl.startswith("slur2-"):
                    kinds = [kl[6:]] * 2
                elif kl in ("slur-start", "slur-stop", "slur-through"):
                    kinds = [kl[5:]]
                elif kl == "arc-to-next":
                    kinds = ["start"]
                elif kl == "arc-from-prev":
                    kinds = ["stop"]
                for kk in kinds:
                    T_slur_ev.append(dict(staff=nm, bar=bar, onset=round(on or 0.0, 4), type=kk, sys=pl["system"], st=pl["staff"],
                                          cell=pl["cell"], tile=t["n"]))

    def fnotes(nm, bar):
        t = [x for x in tiles if x["staff_name"] == nm and int(x["bar"]) == bar]
        if not t:
            return []
        t = t[0]
        return fn.get(t["part"], {}).get(str(t.get("export_bar") or t["bar"]), [])

    def pname(fp):   # file pitch 'Eb5' vs truth pitch name from fill.pname
        return fp

    mlist = {p.get("id"): [m.get("number") for m in p.findall("measure")] for p in root.findall("part")}

    def next_same(nm, bar, onset, pitch):
        """The file's next note of this pitch on this staff's part after (bar, onset): where a tie from here ends."""
        t = [x for x in tiles if x["staff_name"] == nm and int(x["bar"]) == bar]
        if not t:
            return None
        pid, mb = t[0]["part"], str(t[0].get("export_bar") or t[0]["bar"])
        ms = mlist.get(pid) or []
        if mb not in ms:
            return None
        i = ms.index(mb)
        for j, m in enumerate(ms[i:i + 3]):
            for n in sorted(fn.get(pid, {}).get(m, []), key=lambda n: n["onset"]):
                if (j > 0 or n["onset"] > onset) and n["pitch"] == pitch:
                    return n["rg"]
        return None

    def mates(rg):
        """Every written note at the same place (part, bar, onset) as the note `rg`: its chord, both voices."""
        for pid, bars in fn.items():
            for m, ns in bars.items():
                for n in ns:
                    if n["rg"] == rg:
                        return [k["rg"] for k in ns if k["onset"] == n["onset"]]
        return [rg] if rg else []

    res = collections.defaultdict(list)
    # ── ties
    for x in T_ties:
        notes = fnotes(x["staff"], x["bar"])
        tp = x["pitch"]
        same = [n for n in notes if n["onset"] == x["onset"] and n["pitch"] == tp]
        if same:
            n = same[0]
            if n["tie_start"]:
                res["tie_right"].append(dict(x, rg=n["rg"]))
            else:
                sl = [s for s in n["slurs"] if s[0] == "start"]
                res["tie_missing"].append(dict(x, rg=n["rg"], rg_stop=next_same(x["staff"], x["bar"], x["onset"], tp), file_has=("slur starts here" if sl else "nothing")))
        else:
            other = [n for n in notes if n["onset"] == x["onset"]]
            res["tie_waits_on_note"].append(dict(x, file_has=("other pitch " + ",".join(n["pitch"] for n in other)) if other else "no note at onset",
                                                 rg=other[0]["rg"] if other else None))
    tset = {(x["staff"], x["bar"], x["onset"], x["pitch"]) for x in T_ties}
    for b in truth:
        pl = b["place"]
        t = by_place[(pl["system"], pl["staff"], pl["cell"])]
        nm, bar = t["staff_name"], int(t["bar"])
        tv = F.parse_bar(b["events"])
        tnotes = {(round(on, 4), F.pname(p["step"], p["octave"], p["alter"])) for v in tv for on, e in zip(F.onsets(v), v)
                  if not e["rest"] for p in e["pitches"]}
        for n in fnotes(nm, bar):
            if n["tie_start"] and (nm, bar, n["onset"], n["pitch"]) not in tset and (n["onset"], n["pitch"]) in tnotes:
                res["tie_extra"].append(dict(staff=nm, bar=bar, onset=n["onset"], pitch=n["pitch"], rg=n["rg"],
                                             rg_stop=next_same(nm, bar, n["onset"], n["pitch"]), sys=pl["system"],
                                             st=pl["staff"], cell=pl["cell"], tile=t["n"]))
    # ── slurs: pair truth events per staff in page order
    order = lambda e: (e["bar"], e["onset"], 0 if e["type"] == "stop" else 1)
    T_arcs = []
    by_staff = collections.defaultdict(list)
    for e in T_slur_ev:
        if e["type"] != "through":
            by_staff[e["staff"]].append(e)
    for nm, evs in by_staff.items():
        evs.sort(key=order)
        open_ = []
        for e in evs:
            if e["type"] == "start":
                open_.append(e)
            else:
                s = open_.pop() if open_ else None      # the most recent open start: a stale unmatched start never shifts the rest
                T_arcs.append(dict(staff=nm, start=s, stop=e))
        for s in open_:
            T_arcs.append(dict(staff=nm, start=s, stop=None))
    # file slurs: pair by part + number through the measures (export order)
    F_arcs = []
    for p in root.findall("part"):
        pid = p.get("id")
        open_ = {}
        for m in p.findall("measure"):
            for n in fn.get(pid, {}).get(m.get("number"), []):
                for typ, num in n["slurs"]:
                    if typ == "start":
                        open_[num] = (m.get("number"), n)
                    elif typ == "stop":
                        s = open_.pop(num, None)
                        F_arcs.append(dict(part=pid, start=s, stop=(m.get("number"), n)))
        for num, s in open_.items():
            F_arcs.append(dict(part=pid, start=s, stop=None))

    def fplace(pid, mb):
        if mb is None:
            return None
        nm_bar = pb.get((pid, mb[0]))
        if not nm_bar:
            return None
        return (nm_bar[0], nm_bar[1], mb[1]["onset"])
    F2 = []
    for f in F_arcs:
        F2.append(dict(f, s=fplace(f["part"], f["start"]), e=fplace(f["part"], f["stop"])))
    tpl = lambda e: (e["staff"], e["bar"], e["onset"]) if e else None
    used = set()
    for ta in T_arcs:
        s, e = tpl(ta["start"]), tpl(ta["stop"])
        best = None
        for i, f in enumerate(F2):
            if i in used:
                continue
            hs = s is not None and f["s"] == s
            he = e is not None and f["e"] == e
            sc = hs + he
            if sc and (best is None or sc > best[0]):
                best = (sc, i, hs, he)
        rec = dict(staff=ta["staff"], start=s, stop=e, tile_start=(ta["start"] or {}).get("tile"), tile_stop=(ta["stop"] or {}).get("tile"),
                   sysst=((ta["start"] or ta["stop"])["sys"], (ta["start"] or ta["stop"])["st"]))
        rec.update(truth_rg_start=[n["rg"] for n in fnotes(*s[:2]) if n["onset"] == s[2]] if s else [],
                   truth_rg_stop=[n["rg"] for n in fnotes(*e[:2]) if n["onset"] == e[2]] if e else [])
        if best:
            sc, i, hs, he = best
            f = F2[i]
            used.add(i)
            rec.update(file_start=f["s"], file_stop=f["e"], rg_start=f["start"][1]["rg"] if f["start"] else None,
                       rg_stop=f["stop"][1]["rg"] if f["stop"] else None)
            open_end = (s is None) or (e is None)
            if (hs and he) or (open_end and sc == 1):
                res["slur_right"].append(rec)
            else:
                res["slur_wrong_end"].append(rec)
            continue
        # no file slur at either end: a tie there? the notes there?
        sn = [n for n in fnotes(*s[:2]) if n["onset"] == s[2]] if s else []
        en = [n for n in fnotes(*e[:2]) if n["onset"] == e[2]] if e else []
        rec.update(rg_start=[n["rg"] for n in sn], rg_stop=[n["rg"] for n in en],
                   tie_there=any(n["tie_start"] for n in sn) and (not en or any(n["tie_stop"] for n in en)))
        if s and not sn or (e and not en):
            res["slur_waits_on_note"].append(rec)
        elif rec["tie_there"]:
            res["slur_as_tie"].append(rec)
        else:
            res["slur_missing"].append(rec)
    for i, f in enumerate(F2):
        if i in used:
            continue
        ends = [x for x in (f["s"], f["e"]) if x]
        if ends and all((x[0], x[1]) in judged_marks for x in ends):
            res["slur_extra"].append(dict(staff=ends[0][0], start=f["s"], stop=f["e"],
                                          rg_start=f["start"][1]["rg"] if f["start"] else None,
                                          rg_stop=f["stop"][1]["rg"] if f["stop"] else None))
    summ = {k: len(v) for k, v in sorted(res.items())}
    summ["truth_ties"] = len(T_ties)
    summ["truth_slurs"] = len(T_arcs)
    summ["judged_bars"] = len(judged)
    summ["judged_mark_bars"] = len(judged_marks)
    print(json.dumps(summ))
    tied_rg = {n["rg"] for bars in fn.values() for ns in bars.values() for n in ns if n["tie_start"]}
    written_rg = sorted({n["rg"] for bars in fn.values() for ns in bars.values() for n in ns if n["rg"]})
    for k, v in res.items():
        for it in v:
            if k.startswith("tie"):
                it["mate_tied"] = [m for m in mates(it.get("rg")) if m != it.get("rg") and m in tied_rg]
                it["chord_start"] = mates(it.get("rg"))
                it["chord_stop"] = mates(it.get("rg_stop"))
            else:
                for e in ("truth_rg_start", "truth_rg_stop"):
                    it[e + "_chord"] = sorted({m for g in (it.get(e) or []) for m in mates(g)})
    if a.json:
        json.dump(dict(summary=summ, items=res, written=written_rg), open(a.json, "w"), indent=1, default=str)

if __name__ == "__main__":
    main()
