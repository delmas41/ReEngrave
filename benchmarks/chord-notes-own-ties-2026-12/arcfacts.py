"""ROADMAP 2.470 -- the arc facts of one re-adjudicated record, streamed out once into a small file.

    PYTHONPATH=. python3 benchmarks/arcs-from-truth-2026-12/arcfacts.py REC.record.json OUT.json

Keeps: GATHER `page_arc` rows (STAGED page reader: bbox, ends, witnesses, staff), the old detector `arc_box` rows (box path),
the ADJUDICATE `page_arc_binding` runs per page and the old path's `arc_kind` / `tie_pair` / `arc_owner` /
`arc_is_not_an_arc` verdicts, plus every abstention on those quantities. Nothing is decided here.
"""
import json
import pathlib
import sys

from tools.omr.staged.judged import iter_array

OBS = {"page_arc", "arc_box", "system_arc"}
VER = {"page_arc_binding", "arc_kind", "tie_pair", "arc_owner", "arc_is_not_an_arc"}


def main():
    src, dst = pathlib.Path(sys.argv[1]), sys.argv[2]
    out = {"obs": [], "ver": [], "abst": []}
    for o in iter_array(src, "observations"):
        if o.get("quantity") in OBS:
            d = dict(o.get("detail") or {})
            if o["quantity"] == "page_arc":
                d.pop("points", None)
            out["obs"].append(dict(id=o.get("id"), subject=o.get("subject"), quantity=o["quantity"], value=o.get("value"), detail=d))
    for v in iter_array(src, "verdicts"):
        if v.get("quantity") in VER:
            out["ver"].append(v)
    for a in iter_array(src, "abstentions"):
        if a.get("quantity") in VER:
            out["abst"].append(a)
    json.dump(out, open(dst, "w"), default=str)
    print({k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
