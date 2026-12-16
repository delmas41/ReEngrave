"""ROADMAP 2.563 -- ONE plain-JSON streaming pass over a finished record (read-only; never the project's record loader, never the
record lock): keep every row of the listed pages plus every document-level row and every small top-level field, write them as a
record of the same shape (the page slice the exporter can read).

    python3 slice.py RECORD.json OUT.json 1,2,3

One process; prints peak RSS at the end."""
import json
import resource
import sys
import time

import ijson
from ijson.common import ObjectBuilder

ARRS = ("observations", "verdicts", "abstentions")
PAGED = ("glyph", "cell", "staff", "system", "mark", "page", "mg", "measure")


def page_of(subject):
    p = (subject or "").split("/")
    if len(p) >= 2 and p[0] in PAGED and p[1].lstrip("-").isdigit():
        return int(p[1])
    return None


def main(src, out, pages):
    keep = set(pages)
    t = time.time()
    rec = {k: [] for k in ARRS}
    top = {}
    side = {}
    b = None
    depth = 0
    arr = None
    sb = None
    sk = None
    sd = 0
    n_all = 0
    for prefix, ev, val in ijson.parse(open(src, "rb")):
        if b is not None:
            b.event(ev, val)
            if ev in ("start_map", "start_array"):
                depth += 1
            elif ev in ("end_map", "end_array"):
                depth -= 1
            if depth == 0:
                o = b.value
                b = None
                n_all += 1
                pg = page_of(o.get("subject"))
                if pg is None or pg in keep:
                    rec[arr].append(o)
            continue
        if sb is not None:
            sb.event(ev, val)
            if ev in ("start_map", "start_array"):
                sd += 1
            elif ev in ("end_map", "end_array"):
                sd -= 1
            if sd == 0:
                side[sk] = sb.value
                sb = None
            continue
        parts = prefix.split(".")
        if ev == "start_map" and len(parts) == 3 and parts[0] == "record" and parts[1] in ARRS and parts[2] == "item":
            b = ObjectBuilder()
            b.event(ev, val)
            depth = 1
            arr = parts[1]
            continue
        # a small field: record.X (not an array) or a top-level key other than record
        if (len(parts) == 2 and parts[0] == "record" and parts[1] not in ARRS) or (len(parts) == 1 and parts[0] not in ("", "record")):
            if ev in ("start_map", "start_array"):
                sb = ObjectBuilder()
                sb.event(ev, val)
                sk = prefix
                sd = 1
            elif ev not in ("map_key", "end_map", "end_array"):
                side[prefix] = val
    for k, v in side.items():
        p = k.split(".")
        if p[0] == "record":
            rec[p[1]] = v
        else:
            top[p[0]] = v
    top["record"] = rec
    with open(out, "w") as fh:
        json.dump(top, fh, default=float)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    print("done %.0fs rows_seen=%d kept=%s side=%s peak_rss_gb=%.2f" % (time.time() - t, n_all, {k: len(rec[k]) for k in ARRS},
                                                                        sorted(side), rss), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")])
