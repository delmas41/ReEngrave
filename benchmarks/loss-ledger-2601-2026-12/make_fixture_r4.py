"""ROADMAP 2.601 round 4: the fixtures for the hairpin / slash rows, cut from REAL one-page reads made with the lean read that keeps `wedge_anchor` and
`tremolo_binding` (a scratch-root `loss_ledger companion` proof of this branch; no drawing of a case).

  brahms1  : Brahms p1: Bassoon bar 11 (a crescendo read in its own bar), Violin bar 12 and Viola bar 15 (none read in their bars).
  litolff3 : Litolff p3: slash rows (written only if the proof of that page was made).

    python3 benchmarks/loss-ledger-2601-2026-12/make_fixture_r4.py PROOF_ROOT_DIR   # <root>/<commit>/<plate>/companion
"""
import json
import pathlib
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.judged import iter_array  # noqa: E402
from tools.omr.staged.loss_ledger import place_of  # noqa: E402

ROOTDIR = pathlib.Path(sys.argv[1])
OUT = ROOT / "tools" / "omr" / "tests" / "data_loss_ledger_2_601_r4"
CASES = {
    "brahms1": dict(plate="brahms", truth="imslp317803", page=1, places={(0, 0, 4), (0, 12, 0), (0, 3, 3), (0, 3, 4), (0, 9, 4), (1, 10, 0), (1, 8, 0), (1, 7, 6)}, quantities=("wedge_box", "wedge_anchor", "tremolo_binding")),
    "litolff3": dict(plate="litolff", truth="imslp984073", page=3, places={(0, 6, 3), (0, 9, 5), (0, 9, 6), (0, 10, 3), (0, 10, 5)}, quantities=("tremolo_binding",)),
}


def main():
    for name, c in CASES.items():
        plate, page, places = c["plate"], c["page"], c["places"]
        base = next(ROOTDIR.glob("*/%s/companion" % plate), None)
        if base is None:        # no one-page proof of this plate: the saved baseline read (it lacks `tremolo_binding`: the "verdict absent" case)
            base = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-baselines/6937ae8823556fe887e92bcd973c4e6e116c523b") / plate / "companion"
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
        lean = [v for v in iter_array(mr, "lean_reads") if keep(v.get("subject")) or v.get("subject") in stv
                or (v.get("quantity") in c["quantities"] and place_of(v.get("subject")) is not None and place_of(v["subject"])[0] == page)
                or (v.get("quantity") in c["quantities"] and (v.get("subject") or "") == "page/%d" % page)]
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
