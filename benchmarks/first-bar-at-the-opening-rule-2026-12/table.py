"""ROADMAP 2.479 step 0 table, from step0.py's JSON (READ ONLY).

    python3 table.py out/2479/litolff.json [more.json ...] [--rows]

Per system start: d_first = (first accepted barline x - median staff-line left end) / staff space, signed; whether that barline is the
edge-dropped one (<= 2.0 sp, OFF); cell 0's width OFF in spaces; the staff-line left ends' spread; the control (recomputed OFF ==
the record's cell boxes)."""
import json, sys
import numpy as np


def rows(path):
    d = json.load(open(path))
    for s in d["systems"]:
        sp, xl = s["sp"], s["x_lo"]
        bl = [b["x"] for b in s["barlines"]]
        xs = sorted(bl)
        d_first = round((xs[0] - xl) / sp, 2) if xs else None
        d_second = round((xs[1] - xl) / sp, 2) if len(xs) > 1 else None
        off = s["off"]
        starts = [t["x_start"] for t in s["staves"]]
        yield {"doc": path.split("/")[-1].split(".")[0], "p": s["page"], "s": s["system"], "n_staves": len(s["staves"]),
               "d_first": d_first, "d_second": d_second, "cell0_sp": round((off[0][1] - off[0][0]) / sp, 2) if off else None,
               "start_min_sp": round((min(starts) - xl) / sp, 2), "start_max_sp": round((max(starts) - xl) / sp, 2),
               "control": s["off"] == s["record"], "has_record": s["record"] is not None,
               "first_prong": s["barlines"][0]["prong"] if s["barlines"] else None}


if __name__ == "__main__":
    show = "--rows" in sys.argv
    for path in [a for a in sys.argv[1:] if not a.startswith("--")]:
        R = list(rows(path))
        ctrl = sum(r["control"] for r in R)
        print(f"{R[0]['doc']}: {len(R)} systems, control OFF==record {ctrl}/{sum(r['has_record'] for r in R)}")
        df = [r["d_first"] for r in R if r["d_first"] is not None]
        print("  d_first (sp) sorted:", sorted(df))
        print("  cell0 width OFF (sp) min:", min(r["cell0_sp"] for r in R))
        if show:
            for r in R:
                print("   ", r)
