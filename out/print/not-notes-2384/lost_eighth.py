"""2.384: what the saved record says about the beamed eighth the flag ON stopped writing (Litolff p10 0/7/9/9): stems, beam, head_stem."""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "note-length-2381"))
import probe as P  # noqa: E402

d = P.cut("litolff", 10)
g = "glyph/10/0/7/9/9"
with open(d / "verdicts.jsonl") as f:
    for line in f:
        if '"%s"' % g in line:
            o = json.loads(line)
            if o["quantity"] in ("duration", "head_stem", "stem_direction"):
                det = o.get("detail") or {}
                print(o["quantity"], o.get("outcome"), o.get("reason"),
                      json.dumps({k: det.get(k) for k in ("one_beam_count", "beam_evidence", "stems_attached", "flags_attached", "beam_strokes", "stem")}, default=str)[:900])
