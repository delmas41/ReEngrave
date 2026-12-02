"""2.381: what changed in the exported file between two probe runs (OFF tag, ON tag), by head (its written value), plus Sean's judged heads.
    python3 out/print/note-length-2381/compare.py OFFTAG ONTAG"""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
TYPE = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125}


def val(w):
    notes = [x for x in w or [] if not x[3]]
    if not notes:
        return None
    t, dots, blue, _r = notes[0]
    b = TYPE.get(t)
    return None if b is None else (round(b * (2 - 0.5 ** dots), 4), "blue" if blue else "plain")


def main(off_tag, on_tag):
    tg = json.loads((HERE / "targets.json").read_text())
    want = {(t["plate"], t["glyph"]): t for t in tg}
    kinds = collections.Counter()
    lines = []
    judged = []
    for f in sorted(p for p in (HERE / on_tag).glob("*.json") if not p.name.endswith(".mini.json")):
        offp = HERE / off_tag / f.name
        if not offp.exists():
            continue
        a, b = json.loads(offp.read_text()), json.loads(f.read_text())
        pa, pb = a.get("page_heads") or {}, b.get("page_heads") or {}
        for g in sorted(set(pa) | set(pb)):
            va, vb = val((pa.get(g) or {}).get("w")), val((pb.get(g) or {}).get("w"))
            if va != vb:
                k = "gained" if va is None else "lost" if vb is None else "value_changed" if va[0] != vb[0] else "colour_changed"
                kinds[(b["plate"], k)] += 1
                lines.append("%-8s %-14s %-22s %s -> %s   (%s -> %s)" % (b["plate"], k, g, va, vb, (pa.get(g) or {}).get("fate"), (pb.get(g) or {}).get("fate")))
            t = want.get((b["plate"], g))
            if t:
                judged.append("%-8s %-9s %-20s want %.2f   off %s   on %s" % (b["plate"], t["tile"], g, t["want"], va, vb))
        ca, cb = a["census"]["candidate_lost_by_cause"], b["census"]["candidate_lost_by_cause"]
        if ca != cb:
            lines.append("  census %s p%s: %s -> %s" % (b["plate"], b["page"], ca, cb))
    print("\n".join(lines))
    print("CHANGES:", dict(kinds))
    print("JUDGED:")
    print("\n".join(judged))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
