"""ROADMAP 2.554 Measure: a READER-LEVEL INJECTION of the by-ink header C clef reads into a saved gather record (NOT a re-gather), then re-adjudicate +
infer + export on THIS tree. TEST TOOLING.

   python3 inject.py RECORD.json BATCH.json KEY OFF|ON OUT.record.json
KEY is the batch prefix (tch, moz). For every staff where the batch's OFF and ON reads differ: the record's header clef rows of the clef_pagewide /
header_ink source are removed (OFF arm: the 2.539 refusal stands, no clef row; ON arm: a READ C row of the by-ink read is put in their place)."""
import json, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def changed(batch, key):
    out = {}
    for k, v in batch.items():
        if not k.startswith(key + ":"):
            continue
        o, n = v["off"], v["on"]
        if (o.get("kind"), o.get("family"), o.get("why")) != (n.get("kind"), n.get("family"), n.get("why")):
            out[k.split(":", 1)[1]] = v
    return out


def main(rec_path, batch_path, key, arm, dst):
    from tools.omr.staged.record_io import load_record
    from tools.omr.staged.review import rerun as RR
    ch = changed(json.load(open(batch_path)), key)
    whole = load_record(rec_path)
    rec = whole.get("record", whole)
    prov = rec.get("provenance") or whole.get("provenance")
    obs = rec["observations"]
    new = []
    dropped = 0
    for o in obs:
        d = o.get("detail") or {}
        if o["subject"] in ch and o["quantity"] == "claimed_area" and d.get("owner") == "clef" and d.get("source") in ("clef_pagewide", "header_ink") and d.get("standing") == "READ":
            dropped += 1
            continue
        new.append(o)
    added = 0
    if arm == "ON":
        n_ = 0
        for sub, v in ch.items():
            on = v["on"]
            if not (on.get("passed") and on.get("family") == "C"):
                continue
            sp, ll, x0 = v["sp"], v["lines"], v["pin"][0]["x0"]
            for o in obs:                     # the cell and the frame of the staff's own header rows
                if o["subject"] == sub and o["quantity"] == "claimed_area" and (o.get("detail") or {}).get("owner") == "clef":
                    cell = (o.get("detail") or {}).get("cell", 0); frame = o.get("frame", "cell:0"); break
            else:
                cell, frame = 0, "cell:0"
            n_ += 1
            new.append({"id": "obs:c2554_%04d" % n_, "subject": sub, "quantity": "claimed_area", "value": [float(x0), ll[0] - 0.5 * sp, float(x0) + 2.6 * sp, ll[4] + 0.5 * sp],
                        "reader": "cv_claimed_register", "frame": frame, "score": None,
                        "detail": {"cell": cell, "owner": "clef", "owner_row": None, "owner_glyph": None, "unit": "area", "standing": "READ", "source": "clef_pagewide",
                                   "change": False, "kind": on["kind"], "family": "C", "line": on["line"], "residual": on.get("residual"),
                                   "witnesses": ["c_uprights_and_bowls"], "detector_box": None, "shape": None, "space_page_px": sp}, "basis": []})
            added += 1
    rec["observations"] = new
    rec["verdicts"] = []
    print(arm, "staves changed", len(ch), "rows dropped", dropped, "rows added", added, flush=True)
    log, _ = RR.rebuild_gather(rec)
    del rec, whole
    RR.run_stages(log)
    out = log.to_json()
    if prov is not None and isinstance(out, dict):
        out.setdefault("provenance", prov)
    pathlib.Path(dst).write_text(json.dumps(out, default=str))
    print("wrote", dst)


if __name__ == "__main__":
    main(*sys.argv[1:6])
