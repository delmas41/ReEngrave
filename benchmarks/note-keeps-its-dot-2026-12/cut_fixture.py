"""ROADMAP 2.456 -- cut REAL verdict rows into a test fixture. Replays the saved night record's GATHER rows for PAGES through ADJUDICATE..EVALUATE
(flag OFF: `OMR_OWN_DOT_SURVIVES_THE_STEM` unset) and, for each glyph in GLYPHS, keeps what `share_stem_value` read: the head's duration chain as it
stood before the stem's value reached it, the stem's value, and the staff identity verdicts. Usage:
    python3 cut_fixture.py PLATE PAGES(comma) GLYPH[,GLYPH...] OUT.json
"""
import json
import sys

from tools.omr.staged import lane_report as LR
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR


def main(plate, pages, glyphs, out):
    pg = [int(x) for x in pages.split(",")]
    d = LR.ensure_slices(plate, pg, "20261210-night", log=lambda *a: None)
    rec = LR.load_slices(d)
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    del rec
    RR.run_stages(log)
    allv = log.all_verdicts()
    ident = [v.to_json() for v in allv if v.quantity in (Q.INSTRUMENT, Q.SLOT_INDEX, Q.CLEF)]
    cases = {}
    for g in glyphs.split(","):
        sub = Subject.from_key(g)
        chain = [v for v in allv if v.quantity == Q.DURATION and v.subject == sub]
        share = [v for v in chain if v.decider == "share_stem_value"]
        before = []
        for v in chain:
            if v.decider == "share_stem_value":
                break
            before.append(v.to_json())
        sv = [v.to_json() for v in allv if v.quantity == Q.STEM_VALUE and v.subject == sub]
        mates = []
        if sv and isinstance(sv[-1].get("detail"), dict):
            for k in (sv[-1]["detail"].get("members") or []):
                if k == g:
                    continue
                m = Subject.from_key(str(k))
                mates += [v.to_json() for v in allv if v.quantity == Q.DURATION and v.subject == m and v.decider != "share_stem_value"]
        cases[g] = dict(before=before, stem_value=sv[-1] if sv else None, mates=mates,
                        moved_to_on_main=(share[-1].to_json()["value"] if share else None),
                        final=chain[-1].to_json()["value"] if chain else None)
    json.dump(dict(plate=plate, pages=pg, identity=ident, cases=cases), open(out, "w"), indent=1, default=str)
    print(out, {g: (c["moved_to_on_main"] and (c["moved_to_on_main"].get("written"), c["moved_to_on_main"].get("dots"))) for g, c in cases.items()})


if __name__ == "__main__":
    main(*sys.argv[1:5])
