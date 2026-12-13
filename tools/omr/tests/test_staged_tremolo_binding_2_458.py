"""ROADMAP 2.458 -- `tremolo_binding` decides, abstains and records, run through the real harness on the page-2 rows of Litolff 984073 that
`test_tremolo_note_2_458.py` pins (CLAUDE rule 7: Sean's slashed half notes, `fixtures/tremolo_note_2_458_litolff_p2.json`; the six claimed slashes bind)."""
import json
import pathlib

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401  registers them
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Outcome, Q, READERS

FX = json.loads((pathlib.Path(__file__).resolve().parent / "fixtures" / "tremolo_note_2_458_litolff_p2.json").read_text())
PAGE = R.page(2)


def _log(slashes=True, refuse=()):
    log = Log()
    if slashes:
        for s in FX["slashes"]:
            log.observe(PAGE, Q.CLAIMED_AREA, s["page_strokes"], reader=READERS.CV_PAGE_TREMOLO, frame="page", owner="tremolo", unit="ink",
                        standing="READ", source="page_tremolo", how="stem_slash", page_strokes=s["page_strokes"], contested=[], area=s["area"],
                        stem=s["stem"])
    for h in FX["heads"]:
        log.observe(PAGE, Q.CLAIMED_AREA, h["strokes"], reader=READERS.CV_PAGE_TREMOLO, frame="page", owner="head", unit="ink", standing="READ",
                    page_strokes=h["strokes"], members=h["members"], rep=h["rep"], oval=h["box"])
    for k, s in FX["strokes"].items():
        log.observe(PAGE, Q.PAGE_STROKE, s["kind"], reader=READERS.CV_PAGE_TREMOLO, frame="page", ordinal=int(k), bbox_page_px=s["box"],
                    touches=s["touches"])
    return log


def _decide(log):
    log.freeze()
    return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[Q.TREMOLO_BINDING], PAGE)


def test_tremolo_binding_decides_when_a_slash_binds_to_its_note():
    v = _decide(_log())
    assert v.outcome == Outcome.DECIDED
    assert v.reason == "bound" and v.value["bound"] == v.value["stems"] == 6
    assert all(e["head"] for e in v.detail["stems"])               # records the head each stem bound


def test_tremolo_binding_abstains_or_binds_nothing_where_the_page_has_no_slash():
    v = _decide(_log(slashes=False))
    assert v.reason == "no_slash" and v.value == {"stems": 0, "bound": 0}
    assert v.detail["stems"] == []                                # records that nothing was considered

