"""ROADMAP 2.560 -- ONE streaming pass over a finished record, read-only, never through the project's record loader
(so the machine-wide record lock is never taken). Keeps only the rows the census needs and pickles them.

    python3 extract.py RECORD.json OUT.pkl

Kept: every verdict and abstention of the quantities in VQ (basis / correlated dropped), every observation of the
quantities in OQ, the record's small top-level fields, and a count of every (kind, quantity, outcome) row in the file.
One process, one pass, no workers. Prints peak RSS at the end."""
import collections
import pickle
import resource
import sys
import time

import ijson
from ijson.common import ObjectBuilder

VQ = {
    "duration", "event", "voices", "rest_is_not_a_rest", "notehead_is_not_a_notehead", "head_stem", "stem_direction",
    "stem_value", "stem_head_contact", "part_name", "instrument", "meter", "measure_partition",
    "notehead_is_a_whole_rest", "notehead_is_an_eighth_rest", "empty_bar_whole_rest", "empty_bar_rest_search",
    "unboxed_ink_is_a_rest", "head_ink_is_a_rest", "unison_voices", "tuplet_ratio", "dot_role", "glyph_owner",
    "unread_mark", "flag_is_not_a_flag", "onset_column", "clef", "key_signature", "staff_group", "slot_index",
    "staff_ordinal", "system_staff_count", "accidental_owner", "arc_kind", "tie_pair",
}
OQ = {
    "glyph_box", "glyph_conf", "staff_lines", "staff_spacing", "cell_box", "cell_staff_space", "notehead_class",
    "rest", "stem", "flag", "aug_dot", "head_stem_reach", "stem_tip_ink", "printed_bar_number", "staff_extent",
    "tuplet_marker", "notehead_staff_position", "rest_position", "barline_column", "measure_partition",
    "margin_label", "document_identity", "system_membership",
}
DROP = ("basis", "correlated", "considered")
ARR = {"record.observations.item": "o", "record.verdicts.item": "v", "record.abstentions.item": "a",
       "observations.item": "o", "verdicts.item": "v", "abstentions.item": "a"}  # a bare record has no wrapper


def main(src, out):
    t = time.time()
    counts = collections.Counter()
    kept = collections.defaultdict(list)
    top = {}
    b = None
    kind = None
    depth = 0
    side_b = None
    side_key = None
    side_depth = 0
    with open(src, "rb") as f:
        for prefix, ev, val in ijson.parse(f):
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
                    if (kind == "o" and q in OQ) or (kind != "o" and q in VQ):
                        for k in DROP:
                            o.pop(k, None)
                        o["_k"] = kind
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
                    if len(repr(v)) < 200000:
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
            # small top-level fields: 'record.X' (X not one of the three arrays) and any other top key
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
    rss_gb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9  # macOS: bytes
    with open(out, "wb") as fh:
        pickle.dump({"kept": dict(kept), "counts": counts, "top": top, "src": src}, fh, protocol=pickle.HIGHEST_PROTOCOL)
    print("done %.0fs peak_rss_gb=%.2f kept=%s" % (time.time() - t, rss_gb, {q: len(v) for q, v in sorted(kept.items())}),
          flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
