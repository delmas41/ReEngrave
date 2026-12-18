"""2.598 B/C/D: stream a re-adjudicated page record (READ ONLY) and keep only what the dot study reads, as one small json.
    python3 extract.py READJ_RECORD.json OUT.json
Kept: every glyph_box; the dot rows (aug_dot, dot_stroke_ink, dot_staff_position, page_mark_owner, mark_group of a dot box); page_stroke blobs;
claimed_area rows; every duration verdict and every dot_role verdict, 'considered' dropped."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.judged import iter_array
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
KEEP_OBS = {"glyph_box", "aug_dot", "dot_stroke_ink", "dot_staff_position", "page_mark_owner", "page_stroke", "claimed_area", "notehead_staff_position",
            "head_ink", "notehead_class", "cell_staff_space", "stroke_owner"}
obs = {}
n = 0
for o in iter_array(src, "observations"):
    n += 1
    if o.get("quantity") in KEEP_OBS:
        obs.setdefault(o["quantity"], []).append({k: o.get(k) for k in ("id", "subject", "value", "reader", "score", "detail", "frame")})
vs = []
for v in iter_array(src, "verdicts"):
    if v.get("quantity") in ("duration", "dot_role", "glyph_owner", "notehead_is_not_a_notehead", "arc_kind", "arc_is_not_an_arc", "rest_is_not_a_rest",
                             "accidental_is_not_an_accidental", "notehead_is_an_eighth_rest", "articulation_is_not_an_articulation", "stroke_owner"):
        vs.append({k: v.get(k) for k in ("id", "subject", "quantity", "outcome", "value", "decider", "reason", "used", "detail", "candidates")})
out.write_text(json.dumps({"n_obs": n, "obs": obs, "verdicts": vs}, default=str))
print(n, {k: len(x) for k, x in obs.items()}, len(vs))
