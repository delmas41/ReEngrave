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
    # rows are EDITED IN PLACE (other rows name them: owner_row, replaces); a dropped row dangles (DanglingRowId)
    edited = 0
    for o in obs:
        d = o.get("detail") or {}
        if o["subject"] in ch and o["quantity"] == "claimed_area" and d.get("owner") == "clef" and d.get("source") in ("clef_pagewide", "header_ink") and d.get("standing") == "READ":
            on = ch[o["subject"]]["on"]
            if arm == "ON" and on.get("passed") and on.get("family") == "C":
                d["kind"], d["family"], d["line"] = on["kind"], "C", on["line"]
                d["residual"] = on.get("residual")
                if d.get("unit") == "area":
                    d["witnesses"] = ["c_uprights_and_bowls"]; d["shape"] = None; d["detector_box"] = None
            else:                       # the 2.539 refusal: the claim stands narrowed with no kind (C is the family, alto or tenor the candidates)
                d["standing"] = "NARROWED"; d["kind"] = None; d["family"] = "C"; d["line"] = None
                if d.get("unit") == "area":
                    d["witnesses"] = []
            edited += 1
    added = 0
    new = obs
    dropped = edited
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
