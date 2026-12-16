"""ROADMAP 2.554 Measure: a READER-LEVEL INJECTION of the by-ink header C clef reads into a saved gather record (NOT a re-gather), then re-adjudicate +
infer + export on THIS tree. TEST TOOLING.

   python3 inject.py RECORD.json BATCH.json KEY OFF|ON OUT.record.json
KEY is the batch prefix (tch, moz). For every staff where the batch's OFF and ON reads differ: the record's header clef rows of the clef_pagewide /
header_ink source are removed (OFF arm: the 2.539 refusal stands, no clef row; ON arm: a READ C row of the by-ink read is put in their place)."""
import json, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def changed(batch, key, arm):
    """Staves whose header clef claim the by-ink reader (flag ON) or the 2.539 refusal (OFF) rewrites, against what the record holds.
    ROUND 2: every staff where this arm's read is a C clef (passed) or a refused C (family C, not passed), whether or not OFF and ON differ."""
    out = {}
    for k, v in batch.items():
        if not k.startswith(key + ":"):
            continue
        r = v["on"] if arm == "ON" else v["off"]
        o, n = v["off"], v["on"]
        differ = (o.get("kind"), o.get("why"), o.get("family")) != (n.get("kind"), n.get("why"), n.get("family"))
        refused_c = r.get("family") == "C" and not r.get("passed")
        if refused_c or (differ and r.get("family") == "C"):
            out[k.split(":", 1)[1]] = v
    return out


def main(rec_path, batch_path, key, arm, dst):
    from tools.omr.staged.record_io import load_record
    from tools.omr.staged.review import rerun as RR
    ch = changed(json.load(open(batch_path)), key, arm)
    whole = load_record(rec_path)
    rec = whole.get("record", whole)
    prov = rec.get("provenance") or whole.get("provenance")
    obs = rec["observations"]
    # rows are EDITED IN PLACE (other rows name them: owner_row, replaces); a dropped row dangles (DanglingRowId)
    edited = 0
    seen_rows = set()
    for o in obs:
        d = o.get("detail") or {}
        if o["subject"] in ch and o["quantity"] == "claimed_area" and d.get("owner") == "clef" and d.get("source") in ("clef_pagewide", "header_ink") and d.get("standing") == "READ":
            on = ch[o["subject"]]["on" if arm == "ON" else "off"]
            seen_rows.add(o["subject"])
            if on.get("passed") and on.get("family") == "C":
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
    new = list(obs)
    dropped = edited
    # a staff the record holds NO header READ row for (its own read was an abstention): the read is a ROW a real gather would write
    for n_, (sub, v) in enumerate(sorted(ch.items()), 1):
        on = v["on" if arm == "ON" else "off"]
        if sub in seen_rows or not (on.get("passed") and on.get("family") == "C"):
            continue
        sp, ll, x0 = v["sp"], v["lines"], v["pin"][0]["x0"]
        new.append({"id": "obs:c2554_%04d" % n_, "subject": sub, "quantity": "claimed_area", "value": [float(x0), ll[0] - 0.5 * sp, float(x0) + 2.6 * sp, ll[4] + 0.5 * sp],
                    "reader": "cv_claimed_register", "frame": "cell:0", "score": None,
                    "detail": {"cell": 0, "owner": "clef", "owner_row": None, "owner_glyph": None, "unit": "area", "standing": "READ", "source": "clef_pagewide",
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
