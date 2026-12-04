"""ROADMAP 2.378 stage 6f SCOPE -- where two DIFFERENT marks meet on one page stroke, on main today, and whether it reaches the written file.

STAGED, reading only: no pipeline code, no page read, no gather, no replay. Every number is computed from saved records, saved settle dumps and saved exported files.

    python3 benchmarks/claim-order-2026-12/stage6f_count.py dump  PLATE RECORD.json OUTDIR PAGES      # settle dumps (the stroke owner's page settle) from a saved gathered+adjudicated record
    python3 benchmarks/claim-order-2026-12/stage6f_count.py pairs BENCH_DIR [--pages brahms:5,8 litolff:2,4,8]   # different-mark meetings by pair of mark kinds, by how the settle left them
    python3 benchmarks/claim-order-2026-12/stage6f_count.py reach PLATE RECORD.json BENCH_DIR SYMBOLS.json MUSICXML OUT.json PAGES   # per place: what the exported file did

`BENCH_DIR` is laid out as `claim_order_marks.page_dirs` wants: `BENCH/<plate>.p<N>/default/<plate>.p<N>.settle.json`.
A "place" is one set of competing detector boxes (the page strokes that carry exactly the same boxes are one place); a "stroke" is one page stroke.
Run from the repo root with PYTHONPATH=. so `tools` imports.
"""
from __future__ import annotations

import collections
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

from tools.omr.staged import claim_order as CO
from tools.omr.staged import claim_order_marks as CM

STATES = ("decided", "merged", "contested", "refused_claims", "unclaimed")


def cmd_dump(plate: str, record: str, out: str, pages: str) -> None:
    os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
    from tools.omr.staged import claim_order_bench as B
    from tools.omr.staged.record_io import load_record
    from tools.omr.staged.review import rerun as RR
    r = load_record(record)
    rec = dict(r["record"])
    rec["verdicts"] = []                      # the settle is re-run on the GATHER rows alone, as the bench does
    log, _ = RR.rebuild_gather(rec)
    for p in [int(x) for x in pages.split(",")]:
        d = B.settle_dump(log, p)
        os.makedirs("%s/%s.p%d/default" % (out, plate, p), exist_ok=True)
        json.dump(d, open("%s/%s.p%d/default/%s.p%d.settle.json" % (out, plate, p, plate, p), "w"))
        print(plate, p, len(d["page_strokes"]), "page strokes")


def pair_of(entry: Sequence[Any]) -> Optional[Tuple[str, ...]]:
    """The set of MARK KINDS meeting on one page stroke when at least two are different marks; None otherwise."""
    cs = CM.claimants_of(entry)
    if CM.kind_of(cs) != CM.TWO:
        return None
    return tuple(sorted({CO.mark_of(c) for c in cs}))


def count(bench: str, want: Dict[str, List[int]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for plate, page, path in CM.page_dirs(bench):
        if want and page not in want.get(plate, []):
            continue
        ps = json.load(open(path))["page_strokes"]
        o = out.setdefault(plate, dict(pages=[], strokes=0, all_meeting=0, one=0, two=0, pairs=collections.defaultdict(collections.Counter)))
        o["pages"].append(page)
        o["strokes"] += len(ps)
        for e in ps.values():
            cs = CM.claimants_of(e)
            k = CM.kind_of(cs)
            if k is None:
                continue
            o["all_meeting"] += 1
            if k == CM.ONE:
                o["one"] += 1
                continue
            o["two"] += 1
            o["pairs"][pair_of(e)][e[0]] += 1
    return out


def show(out: Dict[str, Any], title: str) -> List[str]:
    L = [title]
    for plate, o in sorted(out.items()):
        two = o["pairs"]
        tc = sum(c["contested"] for c in two.values())
        tr = sum(c["refused_claims"] for c in two.values())
        L.append("%s pages %s: %d page strokes; meeting %d (one mark read twice %d; TWO DIFFERENT MARKS %d, of them contested %d, refused %d)"
                 % (plate, sorted(o["pages"]), o["strokes"], o["all_meeting"], o["one"], o["two"], tc, tr))
        for pair, c in sorted(two.items(), key=lambda kv: -(kv[1]["contested"] + kv[1]["refused_claims"] + 0.001 * sum(kv[1].values())))[:12]:
            L.append("    %-44s %4d strokes: one owner %d (decided %d, merged %d), contested %d, refused %d, unclaimed %d"
                     % (" x ".join(pair), sum(c.values()), c["decided"] + c["merged"], c["decided"], c["merged"], c["contested"], c["refused_claims"], c["unclaimed"]))
    return L


REG = "data/judged-claims/registry.json"
JUDGED = "benchmarks/acceptance/judged-tiles.json"
NOT_TRACKED = "read as a mark; whether it is written is not tracked per box"


def _red_bars(xml_path: str) -> set:
    """`{(part id, measure number)}` of every bar that carries a red (#D00000) mark."""
    red, part, meas = set(), None, None
    for ln in open(xml_path):
        m = re.search(r'<part id="([^"]+)"', ln)
        if m:
            part = m.group(1)
        m = re.search(r'<measure number="([^"]+)"', ln)
        if m:
            meas = m.group(1)
        if "#D00000" in ln and part is not None:
            red.add((part, meas))
    return red


def _status(cls: str, key: str, hosts: Dict[str, dict], vs: Sequence[dict]) -> str:
    """What the record and the exported file say of ONE detector box: written (a note or rest host stands on its key), refused (the mark's own decider said it is not that
    mark), read (the decider said it IS the mark; for a mark that is not a note or rest the file's writing of it is not tracked per box), arpeggiato never written, none."""
    if key in hosts:
        return "WRITTEN as " + str(hosts[key].get("kind")) + " " + str(hosts[key].get("type"))
    for v in vs:
        q = v["quantity"]
        if q.endswith("_is_not_an_arpeggiato"):
            return "REFUSED (not an arpeggiato)" if v.get("value") is True else "READ as an arpeggiato (no arpeggiato is ever exported)"
        if q in ("notehead_is_not_a_notehead", "rest_is_not_a_rest", "accidental_is_not_an_accidental", "dynamic_is_not_a_dynamic", "arc_is_not_an_arc",
                 "ledger_is_not_a_ledger", "keysig_marker_is_not_a_marker", "flag_is_not_a_flag"):
            what = q.split("_is_not_")[0]
            if v.get("outcome") == "decided":
                return "REFUSED (not a %s)" % what if v.get("value") is True else "READ as a %s, %s" % (what, "NOT WRITTEN" if what in ("notehead", "rest") else NOT_TRACKED)
            return "UNDECIDED (%s %s)" % (what, v.get("outcome"))
        if q == "dot_role":
            return "DOT ROLE " + ("%s: %s" % (v.get("outcome"), v.get("value")) if v.get("value") else str(v.get("outcome")))
    return "NO VERDICT"


def _overlap(a: Sequence[float], b: Sequence[float]) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0.0, w) * max(0.0, h)


def cmd_reach(plate: str, record: str, bench: str, symbols: str, xml: str, out: str, pages: str) -> None:
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged.record_io import load_record
    rec = load_record(record)["record"]
    vs_by: Dict[str, List[dict]] = collections.defaultdict(list)
    for v in rec["verdicts"]:
        vs_by[v["subject"]].append(v)
    boxes = LR.glyph_boxes(rec["observations"])
    sym = json.load(open(symbols))
    hosts = {h["rg"]: h for h in sym["hosts"] if h.get("rg")}
    cell_bar: Dict[str, set] = collections.defaultdict(set)
    for h in sym["hosts"]:
        if h.get("rg"):
            cell_bar["/".join(h["rg"].split("/")[:5])].add((h["part"], h["measure"]))
    red = _red_bars(xml)
    reg = [t for t in json.load(open(REG))["tiles"] if t["plate"] == plate]
    jt = [t for t in json.load(open(JUDGED))["tiles"] if t.get("doc") == plate and t.get("subject")]
    places: Dict[Tuple, Dict[str, Any]] = {}
    for pl, page, path in CM.page_dirs(bench):
        if pl != plate or page not in [int(x) for x in pages.split(",")]:
            continue
        for sid, e in json.load(open(path))["page_strokes"].items():
            if CM.kind_of(CM.claimants_of(e)) != CM.TWO:
                continue
            cands = {(c.get("claimant") or c.get("family"), c["key"], c.get("cls")) for c in e[5]}
            k = (page, tuple(sorted(cands)))
            p = places.setdefault(k, dict(page=page, cands=sorted(cands), marks=sorted({CO.mark_of(c[0]) for c in cands}), states=collections.Counter(), strokes=[]))
            p["states"][e[0]] += 1
            p["strokes"].append(sid)
    rows = []
    for (page, _), p in places.items():
        bx = []
        for cl, key, cls in p["cands"]:
            b = boxes.get(key, {}).get("box")
            why = [str(v.get("reason")) for v in vs_by.get(key, []) if "_is_not_" in v["quantity"] or v["quantity"] == "dot_role"]
            bx.append(dict(claimant=cl, mark=CO.mark_of(cl), key=key, cls=cls, box=b, status=_status(cls or "", key, hosts, vs_by.get(key, [])), why=why,
                           written=hosts[key] if key in hosts else None))
        glyphs = [b for b in bx if b["box"]]
        union = [min(b["box"][0] for b in glyphs), min(b["box"][1] for b in glyphs), max(b["box"][2] for b in glyphs), max(b["box"][3] for b in glyphs)] if glyphs else None
        cells = {"/".join(b["key"].split("/")[:5]) for b in bx if b["key"].startswith("glyph/")}
        bars = set().union(*[cell_bar.get(c, set()) for c in cells]) if cells else set()
        claim_cov = [t["id"] + " " + t["kind"] for t in reg if t["page"] == page and t.get("box") and union and _overlap(t["box"], union) > 0
                     and any(_overlap(t["box"], g["box"]) > 0.3 * min(_area(t["box"]), _area(g["box"])) for g in glyphs)]
        note_cov = [t["item"] + "#" + str(t["tile"]) + " " + str(t["answer"]) for t in jt if t["subject"] in {b["key"] for b in bx}]
        rows.append(dict(plate=plate, page=page, marks=p["marks"], states=dict(p["states"]), n_strokes=len(p["strokes"]), boxes=bx, union=union,
                         bars=sorted(bars), bar_known=bool(bars), bar_red=any(b in red for b in bars), judged_claim_tiles=claim_cov, judged_note_tiles=note_cov))
    json.dump(rows, open(out, "w"), indent=1, default=str)
    print(plate, "places", len(rows), "wrote", out)


def _short(s: str) -> str:
    return s.split(" (")[0].split(",")[0].replace("READ as an arpeggiato", "READ arpeggiato")


def standing_marks(r: Dict[str, Any]) -> List[str]:
    """The marks that STAND in the record on a place after ADJUDICATE and EXPORT: a box written as a note or rest stands as that (whatever detector claimant drew it); a box a mark's own
    decider read as the mark stands as its mark; a refused box or one with no verdict does not stand. (An arpeggiato stands in the record but is never exported.)"""
    out = set()
    for b in r["boxes"]:
        s = b["status"]
        if s.startswith("WRITTEN as note"):
            out.add("notehead")
        elif s.startswith("WRITTEN as rest"):
            out.add("rest")
        elif s.startswith("READ as an arpeggiato"):
            out.add("arpeggiato (never exported)")
        elif s.startswith("READ as"):
            out.add(b["mark"])
        elif s.startswith("DOT ROLE decided"):
            out.add("dot")
    return sorted(out)


def classify(r: Dict[str, Any]) -> str:
    st = standing_marks(r)
    exported = [m for m in st if "never exported" not in m]
    if len(exported) >= 2:
        return "TWO marks stand on the one ink"
    if len(exported) == 1:
        return "ONE mark stands, the other box(es) refused or empty"
    return "no mark stands (all refused / no verdict / arpeggiato)"


def cmd_summary(files: Sequence[str], top: int = 8) -> None:
    rows = []
    for f in files:
        rows += json.load(open(f))
    by = collections.defaultdict(list)
    for r in rows:
        by[" x ".join(r["marks"])].append(r)
    def open_(r):
        return r["states"].get("contested", 0) + r["states"].get("refused_claims", 0) > 0
    order = sorted(by.items(), key=lambda kv: -sum(open_(r) for r in kv[1]))
    print("places = sets of competing boxes; OPEN = at least one page stroke contested or refused; all rows:", len(rows), "open:", sum(open_(r) for r in rows))
    for pair, rs in order[:top]:
        op = [r for r in rs if open_(r)]
        print("\n%s: %d places (%d strokes); open %d (%d strokes); red bar known %d, in a red bar %d; judged claim tile %d, judged note tile %d"
              % (pair, len(rs), sum(r["n_strokes"] for r in rs), len(op), sum(r["n_strokes"] for r in op), sum(r["bar_known"] for r in op), sum(r["bar_red"] for r in op),
                 sum(bool(r["judged_claim_tiles"]) for r in op), sum(bool(r["judged_note_tiles"]) for r in op)))
        cc = collections.Counter(classify(r) for r in op)
        for k, n in cc.most_common():
            red_n = sum(1 for r in op if classify(r) == k and r["bar_red"])
            print("   -> %3d  %s   (of them in a red bar %d)" % (n, k, red_n))
        c = collections.Counter()
        for r in op:
            c[" | ".join(sorted("%s:%s" % (b["mark"], _short(b["status"])) for b in r["boxes"] if b["claimant"] not in ("barline",)))] += 1
        for k, n in c.most_common(7):
            print("   %3d  %s" % (n, k))


def _area(b: Sequence[float]) -> float:
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def main(argv: Sequence[str]) -> int:
    if argv[0] == "summary":
        cmd_summary(argv[1:])
        return 0
    if argv[0] == "reach":
        cmd_reach(*argv[1:8])
        return 0
    if argv[0] == "dump":
        cmd_dump(*argv[1:5])
        return 0
    if argv[0] == "pairs":
        want: Dict[str, List[int]] = {}
        if "--pages" in argv:
            for tok in argv[argv.index("--pages") + 1:]:
                pl, _, ps = tok.partition(":")
                want[pl] = [int(x) for x in ps.split(",")]
        print("\n".join(show(count(argv[1], want), "bench " + argv[1])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
