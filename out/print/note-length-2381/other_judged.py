"""2.381: Sean's judged heads of OTHER sheets (dropped-at-render, no-pitch; 2026-11-30) on the measured pages: written value OFF vs ON.
    python3 out/print/note-length-2381/other_judged.py OFFTAG ONTAG"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
SHEETS = HERE.parent / "ledger-sheets"
REAL = {"eighth note": 0.5, "dotted quarter": 1.5, "quarter note": 1.0, "dotted half": 3.0, "half note": 2.0, "dotted eighth": 0.75,
        "sixteenth note": 0.25, "whole note": 4.0}
TYPE = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125}


def val(w):
    n = [x for x in w or [] if not x[3]]
    if not n or TYPE.get(n[0][0]) is None:
        return None
    return round(TYPE[n[0][0]] * (2 - 0.5 ** n[0][1]), 4)


def main(off, on):
    tally = {"same": 0, "changed": 0}
    for nm in ("dropped_at_render_brahms", "dropped_at_render_litolff", "no_pitch_brahms"):
        plate = nm.split("_")[-1]
        m = json.loads((SHEETS / ("%s_24.manifest.json" % nm)).read_text())
        a = json.loads((SHEETS / ("answers_%s.json" % nm)).read_text())["answers"]
        for t in m["tiles"]:
            want = REAL.get(a.get(str(t["tile"]), ""))
            if want is None:
                continue
            f = "%s-p%d.json" % (plate, t["place"]["page"])
            if not (HERE / on / f).exists():
                continue
            g = t["glyph"]
            vo = val((json.loads((HERE / off / f).read_text()).get("page_heads") or {}).get(g, {}).get("w"))
            vn = val((json.loads((HERE / on / f).read_text()).get("page_heads") or {}).get(g, {}).get("w"))
            tally["same" if vo == vn else "changed"] += 1
            print("%-28s tile %-3s %-20s Sean %.2f  off %s  on %s%s" % (nm, t["tile"], g, want, vo, vn, "" if vo == vn else "   <-- CHANGED"))
    print(tally)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
