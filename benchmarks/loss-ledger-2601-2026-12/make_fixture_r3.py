"""ROADMAP 2.601 round 3: the fixtures for the four label fixes, cut from the REAL saved read 6937ae882 (no drawing of a case).

  litolff4 : Litolff p4, system 1, Violin staves 7 and 8, bar 99 (cell 1): a staccato whose nearest decided dot is the other violin's;
             a bar whose written beats and lengths are his (its notes were not "written at another beat").
  brahms4  : Brahms p4: Clarinet bar 73 (its time slid after our extra note at beat 0); Contrabass bars 59-60 (a tied-in Fb4 hangs on its
             origin); Violin bars 68-69 (the origin B4 is written right, the tied note is not); Bassoon bar 63 (an extra dynamic of ours).

    python3 benchmarks/loss-ledger-2601-2026-12/make_fixture_r3.py [BASELINE_DIR]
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
                    "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-baselines/6937ae8823556fe887e92bcd973c4e6e116c523b")
OUT = ROOT / "tools" / "omr" / "tests" / "data_loss_ledger_2_601_r3"
CASES = {
    "litolff4": dict(plate="litolff", truth="imslp984073", page=4, places={(1, 7, 1), (1, 8, 1)}),
    "brahms4": dict(plate="brahms", truth="imslp317803", page=4,
                    places={(1, 2, 3), (0, 13, 0), (0, 13, 1), (0, 9, 9), (0, 9, 10), (0, 3, 4)}),
}


def main():
    for name, c in CASES.items():
        plate, page, places = c["plate"], c["page"], c["places"]
        base = BASE / plate
        out = OUT / name
        out.mkdir(parents=True, exist_ok=True)

        def keep(subject):
            pl = place_of(subject)
            return pl is not None and pl[0] == page and pl[1:] in places

        s = json.loads((base / ("%s.off.symbols.json" % plate)).read_text())
        hosts = [h for h in s["hosts"] if keep(h.get("rg"))]
        parts = sorted({h["part"] for h in hosts})
        measures = {str(h["measure"]) for h in hosts} | {"1"}
        tree = ET.parse(base / ("%s.off.musicxml" % plate))
        root = tree.getroot()
        pl = root.find("part-list")
        for sp in list(pl):
            if sp.tag != "score-part" or sp.get("id") not in parts:
                pl.remove(sp)
        for part in list(root.findall("part")):
            if part.get("id") not in parts:
                root.remove(part)
                continue
            for m in list(part.findall("measure")):
                if m.get("number") not in measures:
                    part.remove(m)
        tree.write(out / "fixture.musicxml", encoding="unicode")
        mr = base / ("%s.off.mini-record.json" % plate)
        obs = [o for o in iter_array(mr, "observations") if keep(o.get("subject"))]
        vs = [{k: v[k] for k in v if k not in ("considered", "used", "correlated", "basis")} for v in iter_array(mr, "verdicts") if keep(v.get("subject"))]
        stv = {"staff/%d/%d/%d" % (page, sy, st) for sy, st, ce in places}
        lean = [v for v in iter_array(mr, "lean_reads") if keep(v.get("subject")) or v.get("subject") in stv]
        (out / "fixture.mini-record.json").write_text(json.dumps(dict(observations=obs, abstentions=[], verdicts=vs, lean_reads=lean), default=str))
        sym = dict(plate=plate, arm="fixture", hosts=hosts, unprinted=[u for u in s["unprinted"] if keep(u.get("rg"))],
                   loose=[l_ for l_ in s["loose"] if keep(l_.get("rg"))],
                   red_bar_reasons={k: dict(list=[b for b in (v or {}).get("list") or [] if b["page"] == page and (b["system"], b["staff"], b["cell"]) in places])
                                    for k, v in (s.get("red_bar_reasons") or {}).items()})
        (out / "fixture.symbols.json").write_text(json.dumps(sym, default=str))
        (out / "fixture.extra.json").write_text("[]")
        t = json.loads((ROOT / "data" / "hand-truth" / "bars" / c["truth"] / ("%d.json" % page)).read_text())
        t["bars"] = [b for b in t["bars"] if (b["place"]["system"], b["place"]["staff"], b["place"]["cell"]) in places]
        (out / "truth.json").write_text(json.dumps(t, indent=0))
        print(name, "parts", parts, "measures", sorted(measures), len(obs), "boxes", len(vs), "verdicts", len(lean), "lean", len(hosts), "hosts", len(t["bars"]), "bars")


if __name__ == "__main__":
    main()
