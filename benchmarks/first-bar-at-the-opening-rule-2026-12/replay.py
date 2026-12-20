"""ROADMAP 2.479 landing test lines 1-2, by RECOMPUTATION (no gather): every system's boundaries OFF and ON from the page-wide pass's own
inputs saved by step0.py (staves' x extent + spacing, every accepted barline), through the real `measure_extractor._measure_x_boundaries`.

    python3 replay.py out/2479/litolff.json [...] [--rows]

Per document: systems, systems whose boundaries differ OFF vs ON, the control (OFF == the record's cell boxes), and per held-out system
start cell 0's width OFF -> ON in spaces."""
import json, os, sys
from types import SimpleNamespace as NS

sys.path.insert(0, ".")
from tools.omr import measure_extractor as me


def boundaries(s, on):
    staves = [NS(x_start=t["x_start"], x_end=t["x_end"], line_spacing_px=t["sp"]) for t in s["staves"]]
    bls = [NS(x=b["x"]) for b in s["barlines"]]
    os.environ[me.FIRST_BAR_AT_OPENING_RULE_ENV] = "1" if on else "0"
    counts = {}
    return [list(b) for b in me._measure_x_boundaries(bls, staves, counts=counts)], counts


if __name__ == "__main__":
    show = "--rows" in sys.argv
    for path in [a for a in sys.argv[1:] if not a.startswith("--")]:
        d = json.load(open(path))
        n = diff = ctrl = 0
        lines = []
        for s in d["systems"]:
            off, c_off = boundaries(s, False)
            on, c_on = boundaries(s, True)
            n += 1
            ctrl += off == s["record"]
            sp = s["sp"]
            if off != on or c_off != c_on:
                diff += 1
            if show:
                lines.append(f"  p{s['page']} s{s['system']}: cells {len(off)}->{len(on)}  cell0 {round((off[0][1]-off[0][0])/sp,2)} -> "
                             f"{round((on[0][1]-on[0][0])/sp,2)} sp  start {off[0][0]}->{on[0][0]}  first-barline {off[0][1]}->{on[0][1]}"
                             f"{'  SAME' if off == on else ''}  counts {c_off}->{c_on}" if c_off != c_on else
                             f"  p{s['page']} s{s['system']}: cells {len(off)}->{len(on)}  cell0 {round((off[0][1]-off[0][0])/sp,2)} -> "
                             f"{round((on[0][1]-on[0][0])/sp,2)} sp  start {off[0][0]}->{on[0][0]}  first-barline {off[0][1]}->{on[0][1]}"
                             f"{'  SAME' if off == on else ''}")
        print(f"{path.split('/')[-1]}: {n} systems; boundaries or counts differ OFF vs ON: {diff}; control OFF==record {ctrl}/{n}")
        for l in lines:
            print(l)
