"""ROADMAP 2.601: cut the loss ledger's fast-tier fixture from a REAL saved read (no drawing of what we think a case is).

Litolff p2, system 0, Flutes and Oboes (staves 0-1, parts P1-P2), bars 17-22 (cells 0-5): the written file's two parts (measures
1-22, so divisions / clef / key stand as written), the mini-record's glyph boxes and verdicts on those cells, the symbols file's
hosts / unprinted / loose / red-bar reasons there, the page-2 arc runs homed on those staves, and Sean's bars for those cells.

    python3 benchmarks/loss-ledger-2601-2026-12/make_fixture.py [BASELINE_DIR]
"""
import json
import pathlib
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.judged import iter_array  # noqa: E402
from tools.omr.staged.loss_ledger import place_of  # noqa: E402

BASE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                    "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-baselines/e05e3d7a6cd116eb18c65f8e4aa6bbb99849cbda/litolff")
OUT = ROOT / "tools" / "omr" / "tests" / "data_loss_ledger_2_601"
PAGE, SYSTEM, STAVES, CELLS, PARTS, LAST_MEASURE = 2, 0, (0, 1), range(0, 6), ("P1", "P2"), 22


def keep(subject):
    pl = place_of(subject)
    return pl is not None and pl[0] == PAGE and pl[1] == SYSTEM and pl[2] in STAVES and pl[3] in CELLS


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # the written file: two parts, measures up to 22
    tree = ET.parse(BASE / "litolff.off.musicxml")
    root = tree.getroot()
    pl = root.find("part-list")
    for sp in list(pl):
        if sp.tag == "score-part" and sp.get("id") not in PARTS:
            pl.remove(sp)
        elif sp.tag != "score-part":
            pl.remove(sp)
    for part in list(root.findall("part")):
        if part.get("id") not in PARTS:
            root.remove(part)
            continue
        for m in list(part.findall("measure")):
            try:
                n = int(m.get("number"))
            except (TypeError, ValueError):
                n = 999
            if n > LAST_MEASURE:
                part.remove(m)
    tree.write(OUT / "fixture.musicxml", encoding="unicode")
    # the mini-record
    obs = [o for o in iter_array(BASE / "litolff.off.mini-record.json", "observations") if keep(o.get("subject"))]
    vs = []
    for v in iter_array(BASE / "litolff.off.mini-record.json", "verdicts"):
        if keep(v.get("subject")):
            v = {k: v[k] for k in v if k not in ("considered", "used", "correlated", "basis")}
            vs.append(v)
    (OUT / "fixture.mini-record.json").write_text(json.dumps(dict(observations=obs, abstentions=[], verdicts=vs), default=str))
    # the symbols file
    s = json.loads((BASE / "litolff.off.symbols.json").read_text())
    sym = dict(plate="litolff", arm="fixture",
               hosts=[h for h in s["hosts"] if keep(h.get("rg"))],
               unprinted=[u for u in s["unprinted"] if keep(u.get("rg"))],
               loose=[l_ for l_ in s["loose"] if keep(l_.get("rg"))],
               red_bar_reasons={k: dict(list=[b for b in (v or {}).get("list") or []
                                              if (b["page"], b["system"]) == (PAGE, SYSTEM) and b["staff"] in STAVES and b["cell"] in CELLS])
                                for k, v in (s.get("red_bar_reasons") or {}).items()})
    (OUT / "fixture.symbols.json").write_text(json.dumps(sym, default=str))
    # the arc runs homed on the two staves
    ex = json.loads((BASE / "litolff.off.extra.json").read_text())
    keep_runs = []
    for v in ex:
        if v.get("subject") != "page/%d" % PAGE:
            continue
        runs = [r for r in (v.get("detail") or {}).get("runs") or []
                if r.get("home") in ("staff/%d/%d/%d" % (PAGE, SYSTEM, st) for st in STAVES)
                and any(keep((r.get(sd) or {}).get("head")) for sd in ("left", "right"))]
        keep_runs.append(dict(subject=v["subject"], quantity=v["quantity"], detail=dict(runs=runs)))
    (OUT / "fixture.extra.json").write_text(json.dumps(keep_runs, default=str))
    # Sean's bars for those cells (a copy: the generated truth is never edited)
    t = json.loads((ROOT / "data" / "hand-truth" / "bars" / "imslp984073" / ("%d.json" % PAGE)).read_text())
    t["bars"] = [b for b in t["bars"] if b["place"]["system"] == SYSTEM and b["place"]["staff"] in STAVES and b["place"]["cell"] in CELLS]
    (OUT / "truth.json").write_text(json.dumps(t, indent=0))
    print("fixture:", OUT, len(obs), "boxes", len(vs), "verdicts", len(sym["hosts"]), "hosts", len(t["bars"]), "bars",
          sum(len(r["detail"]["runs"]) for r in keep_runs), "arc runs")


if __name__ == "__main__":
    main()
