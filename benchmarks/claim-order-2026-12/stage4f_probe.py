"""ROADMAP 2.378 stage 4f probe: what the key readers file and what ADJUDICATE / INFER say, for chosen staves of one saved page, flag state from the environment.

    BENCH_REREAD=1 OMR_HEADER_OWN_INK=0|1 python3 benchmarks/claim-order-2026-12/stage4f_probe.py litolff 2 OUT.json sys:staff [sys:staff ...]

Re-reads the header pass exactly as `claim_order replay` does (`claim_order_replay.reread`), rebuilds the log, runs ADJUDICATE + INFER and dumps, per staff,
the key rows (slots, pieces, extra pieces, area), the key verdict and every key verdict INFER wrote. Reads only; changes nothing."""
import json
import os
import pathlib
import sys

from tools.omr.staged import lane_report as LR
from tools.omr.staged import claim_order_bench as B
from tools.omr.staged import claim_order_replay as RP
from tools.omr.staged import record as R
from tools.omr.staged.record import Q, Scope
from tools.omr.staged.review import rerun as RR


def main(argv):
    plate, page, out = argv[0], int(argv[1]), pathlib.Path(argv[2])
    want = [tuple(int(v) for v in a.split(":")) for a in argv[3:]]
    os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
    rec = LR.load_slices(B.SLICES / plate / ("p%d" % page))
    rec["verdicts"] = []
    flags = [k for k in ("OMR_HEADER_OWN_INK",) if os.environ.get(k)]
    os.environ["BENCH_REREAD_FLAGS"] = json.dumps(flags)
    rec, rep = RP.reread(rec, plate, page)
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    res = {"flag": os.environ.get("OMR_HEADER_OWN_INK"), "staves": {}}
    for (s, st) in want:
        sub = R.staff(page, s, st)
        d = {"areas": [], "verdicts": [], "markers": []}
        for r in log.rows(Q.CLAIMED_AREA, sub, scope=Scope.SELF_AND_DESCENDANTS):
            dd = r.detail or {}
            if dd.get("owner") in ("key_signature", "clef", "leading_column") and dd.get("cell") in (0, None):
                d["areas"].append(dict(id=r.id, reader=r.reader, value=r.value, detail={k: v for k, v in dd.items() if k not in ("boxes_inside",)}))
        for v in log.verdicts(Q.KEY_SIGNATURE, sub, scope=Scope.SELF_AND_DESCENDANTS):
            d["verdicts"].append(dict(id=v.id, subject=v.subject.to_key(), outcome=str(v.outcome), value=v.value, decider=v.decider, reason=v.reason,
                                      supersedes=v.supersedes, detail=getattr(v, "detail", None)))
        for r in log.rows(Q.KEYSIG_MARKER, sub, scope=Scope.SELF_AND_DESCENDANTS):
            d["markers"].append(dict(subject=r.subject.to_key(), value=r.value, detail=r.detail))
        for r in log.refusals(Q.KEY_SIGNATURE, sub, scope=Scope.SELF_AND_DESCENDANTS):
            d.setdefault("abstentions", []).append(dict(reason=getattr(r, "reason", None), detail=getattr(r, "detail", None)))
        res["staves"]["%d:%d" % (s, st)] = d
    # stage 4f: every clef companion row on the page that gave up a stem (flag ON only): where, which stroke, whole or cut
    res["key_stem_rows"] = [dict(subject=r.subject.to_key(), cell=(r.detail or {}).get("cell"), key_stem=(r.detail or {}).get("key_stem"), rect=(r.detail or {}).get("rect"),
                                 named=(r.detail or {}).get("page_strokes"))
                            for r in log.rows(Q.CLAIMED_AREA, R.page(page), scope=Scope.SELF_AND_DESCENDANTS)
                            if (r.detail or {}).get("source") == "header_ink" and (r.detail or {}).get("key_stem")]
    out.write_text(json.dumps(res, indent=1, default=str))
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:])
