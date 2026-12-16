"""ROADMAP 2.564 -- ONE plain-JSON streaming pass over a finished staged record, read-only.

    python3 extract.py RECORD.json OUTDIR

Never the project's record loader (so the machine-wide record lock is never taken), one process, no workers.
Writes, in OUTDIR:
  funnel.pkl          the rows the funnel needs (head/rest candidates and every verdict that can drop one), basis dropped
  slices/p<N>.<kind>.jsonl  every row of page N (observations / verdicts / abstentions); doc.<kind>.jsonl the rows of no page;
                      pools.json the record's id-list pools. `export_slice.py` builds a SMALL page-slice record from these
                      (two or three pages at a time) and runs the real EXPORT on it.
Verdict fields `considered` / `correlated` are dropped everywhere; `basis` is kept only on PITCH and ACCIDENTAL verdicts
(the two quantities export walks a basis for: `export._how_decided`, `_clef_change_cells`).
Prints peak RSS at the end."""
import collections
import json
import os
import pickle
import resource
import sys
import time

import ijson
from ijson.common import ObjectBuilder

# observations kept whole for the funnel
OQ = {
    "glyph_box", "glyph_conf", "notehead_class", "rest", "unboxed_rest_shape", "cell_box", "cell_staff_space",
    "barline_column", "measure_partition", "staff_extent", "page_mark_owner", "claimed_area", "notehead_staff_position",
    "system_membership", "staff_lines", "head_ink", "notehead_ink",
}
# verdicts / abstentions kept for the funnel
VQ = {
    "notehead_is_not_a_notehead", "rest_is_not_a_rest", "notehead_is_a_whole_rest", "notehead_is_an_eighth_rest",
    "glyph_owner", "duration", "pitch", "notehead_position", "event", "voices", "unison_voices", "unboxed_ink_is_a_rest",
    "head_ink_is_a_rest", "empty_bar_whole_rest", "meter", "head_stem", "stem_value", "stem_direction", "part_name",
    "instrument", "staff_group", "measure_partition", "unread_mark", "staff_ordinal", "system_staff_count",
}
KEEP_BASIS = {"pitch", "accidental"}
ARR = {"record.observations.item": "observations", "record.verdicts.item": "verdicts",
       "record.abstentions.item": "abstentions",
       "observations.item": "observations", "verdicts.item": "verdicts", "abstentions.item": "abstentions"}
PAGE_KINDS = ("glyph", "cell", "staff", "system", "mark", "page", "mg", "measure")


def page_of(subject):
    """Same rule as `lane_report.page_of` (copied so this script imports nothing from the project)."""
    p = (subject or "").split("/")
    if len(p) >= 2 and p[0] in PAGE_KINDS and p[1].lstrip("-").isdigit():
        return int(p[1])
    return None


def main(src, outdir):
    t = time.time()
    os.makedirs(os.path.join(outdir, "slices"), exist_ok=True)
    counts = collections.Counter()
    kept = collections.defaultdict(list)
    top = {}
    handles = {}

    def fh(page, kind):
        k = (page, kind)
        if k not in handles:
            name = ("p%d" % page) if page is not None else "doc"
            handles[k] = open(os.path.join(outdir, "slices", "%s.%s.jsonl" % (name, kind)), "w")
        return handles[k]

    b = None
    kind = None
    depth = 0
    side_b = None
    side_key = None
    side_depth = 0
    with open(src, "rb") as f:
        for prefix, ev, val in ijson.parse(f, use_float=True):
            if b is not None:
                b.event(ev, val)
                if ev in ("start_map", "start_array"):
                    depth += 1
                elif ev in ("end_map", "end_array"):
                    depth -= 1
                if depth == 0:
                    o = b.value
                    b = None
                    q = o.get("quantity")
                    counts[(kind, q, o.get("outcome"))] += 1
                    if kind == "verdicts":
                        o.pop("considered", None)
                        o.pop("correlated", None)
                        if q not in KEEP_BASIS:
                            o.pop("basis", None)
                    fh(page_of(o.get("subject")), kind).write(json.dumps(o, separators=(",", ":")) + "\n")
                    if (kind == "observations" and q in OQ) or (kind != "observations" and q in VQ):
                        o.pop("basis", None)
                        o["_k"] = kind[0]
                        kept[q].append(o)
                continue
            if side_b is not None:
                side_b.event(ev, val)
                if ev in ("start_map", "start_array"):
                    side_depth += 1
                elif ev in ("end_map", "end_array"):
                    side_depth -= 1
                if side_depth == 0:
                    v = side_b.value
                    side_b = None
                    if side_key.endswith("pools"):
                        with open(os.path.join(outdir, "slices", "pools.json"), "w") as pf:
                            json.dump(v, pf)
                        top[side_key] = "<pools: %d>" % len(v)
                    elif len(repr(v)) < 200000:
                        top[side_key] = v
                    else:
                        top[side_key] = "<%d chars, not kept>" % len(repr(v))
                continue
            if ev == "start_map" and prefix in ARR:
                b = ObjectBuilder()
                kind = ARR[prefix]
                b.event(ev, val)
                depth = 1
                continue
            parts = prefix.split(".")
            is_side = (len(parts) == 2 and parts[0] == "record" and parts[1] not in ("observations", "verdicts", "abstentions")) \
                or (len(parts) == 1 and parts[0] not in ("", "record", "observations", "verdicts", "abstentions"))
            if is_side:
                if ev in ("start_map", "start_array"):
                    side_b = ObjectBuilder()
                    side_b.event(ev, val)
                    side_key = prefix
                    side_depth = 1
                elif ev not in ("map_key", "end_map", "end_array"):
                    top[prefix] = val
    for h in handles.values():
        h.close()
    rss_gb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9  # macOS: bytes
    with open(os.path.join(outdir, "funnel.pkl"), "wb") as out:
        pickle.dump({"kept": dict(kept), "counts": counts, "top": top, "src": src}, out, protocol=pickle.HIGHEST_PROTOCOL)
    print("done %.0fs peak_rss_gb=%.2f kept=%s" % (time.time() - t, rss_gb,
                                                     {q: len(v) for q, v in sorted(kept.items())}), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
