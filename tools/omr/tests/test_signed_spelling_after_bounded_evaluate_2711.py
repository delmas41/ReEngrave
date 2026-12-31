"""ROADMAP 2.711 -- a 2.669 open spelling filed by the BOUNDED second EVALUATE is still chosen by INFER (STAGED; CLAUDE.md [2.7]).

THE CASE, cut from real saved GATHER rows: full-size Litolff (imslp575951) PDF page 10, system 1, staff 3 (Fagotti), bar 1 -- a half-note
chord after a tie, a natural before its E, a bass clef printed just after it. The rows are the case-book "book" slice
(`case_book.slice_rows`, key (10, 1, 3, 1)) of the page-10 slice of the 2026-12-26 night record
(`beethoven5-litolff-fullsize-mvt1-whole-20261226-night.record.json`), in `fixtures/accidental_spelling_2711_lit_p10.json.gz`.

THE CAUSE: the staff's key is not read on this system (`adjudicate_key_signature` abstains), so INFER's `fill_part_key` fills it (three
flats). Only then does the bounded second EVALUATE (`evaluate.run_over`) bring `respell_accidental` over the staff, and with the natural
read by its own ink and left open, 2.669 rule 1 files a NARROWING (E-flat from the key, E-natural from the sign) -- after INFER's one pass.
Before the fix nothing chose it and EXPORT raised "2.669: an alteration left open ... reached EXPORT unchosen" on glyph/10/1/3/1/4,
stopping the whole export.

THE CONTROL CAN FAIL: `test_without_the_bounded_choice_export_raises` runs the same rows with the new step replaced by a no-op and
expects the raise (seen 2026-12-28 on origin/main f936bf411 before the fix: RuntimeError on glyph/10/1/3/1/4). Each decide is about
two minutes and 3.3 GB: slow tier.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib

import pytest

from tools.omr.staged import infer

FIX = pathlib.Path(__file__).resolve().parent / "fixtures" / "accidental_spelling_2711_lit_p10.json.gz"
NOTE = "glyph/10/1/3/1/4"            # the E with the natural before it (the note EXPORT raised on)
LATER = "glyph/10/1/3/3/1"           # the third bar's E, a sign tied to it the same way -- the next note that would have raised
STAFF = "staff/10/1/3"

_OUT: dict = {}


def _clear_omr_env():
    saved = {k: os.environ.pop(k) for k in [k for k in os.environ if k.startswith("OMR_")]}
    os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
    return saved


def _decide(arm: str):
    """The real five stages and the traced export over the case's rows, every OMR_ switch unset (plus the arm's own change)."""
    if arm in _OUT:
        return _OUT[arm]
    from tools.omr.staged import case_book as CB
    from tools.omr.staged.review import rerun as RR
    from tools.omr.staged import export as E, lane_report as L
    rec = json.loads(gzip.decompress(FIX.read_bytes()))["record"]
    saved = _clear_omr_env()
    real = infer.choose_after_bounded_evaluate
    try:
        if arm == "switch_off":
            os.environ["OMR_SIGNED_SPELLING_FIRST"] = "0"
        if arm == "no_bounded_choice":
            infer.choose_after_bounded_evaluate = lambda log, filed, report, progress=False: report
        log, _ = RR.rebuild_gather(rec)
        RR.run_stages(log)
        j, summ = log.to_json(), log.summary()
        del log
        try:
            with L.traced_export():
                xml, _report = E.to_musicxml({"record": j, "summary": summ})
            raised = None
        except RuntimeError as e:
            xml, raised = None, str(e)
        CB.release_spelled()
    finally:
        infer.choose_after_bounded_evaluate = real
        for k in [k for k in os.environ if k.startswith("OMR_")]:
            os.environ.pop(k)
        os.environ.update(saved)
    _OUT[arm] = (j, xml, raised)
    return _OUT[arm]


def _standing(j: dict, quantity: str, subject: str):
    """The verdict of `quantity` on `subject` that nothing supersedes."""
    vs = [v for v in j["verdicts"] if v["quantity"] == quantity and v["subject"] == subject]
    gone = {v.get("supersedes") for v in j["verdicts"] if v.get("supersedes")}
    live = [v for v in vs if v["id"] not in gone]
    return live[-1] if live else None


def _by_id(j: dict) -> dict:
    return {v["id"]: v for v in j["verdicts"]}


@pytest.mark.slow
def test_the_case_still_reaches_the_bounded_pass():
    """The precondition the case was cut for: the Fagotti key is not read here and INFER fills it. If the tree now reads it, the
    narrowing is filed in the first pass and this file no longer tests the bounded one: re-cut it from a staff whose key INFER fills."""
    j, _xml, _raised = _decide("fixed")
    key = _standing(j, "key_signature", STAFF)
    assert key is not None and key["decider"] == "infer:fill_part_key" and key["value"] == -3, key


@pytest.mark.slow
@pytest.mark.parametrize("note", [NOTE, LATER])
def test_infer_chooses_the_signed_spelling_after_the_bounded_evaluate(note):
    j, _xml, raised = _decide("fixed")
    assert raised is None, raised
    v = _standing(j, "accidental", note)
    assert v["outcome"] == "decided" and v["decider"] == "infer:choose_signed_spelling" and v["value"] == "natural", v
    prior = _by_id(j)[v["supersedes"]]
    # the narrowing INFER chose within: 2.669 rule 1's, filed by the bounded pass on the key INFER filled, its own two candidates kept
    assert prior["outcome"] == "narrowed" and prior["decider"] == "respell_accidental", prior
    assert sorted(c["value"] for c in prior["candidates"]) == ["b", "natural"]
    assert any(_by_id(j).get(b, {}).get("decider") == "infer:fill_part_key" for b in prior["basis"]), prior["basis"]
    assert sorted(c["value"] for c in v["candidates"]) == ["b", "natural"]          # carried, so EXPORT writes it blue with both


@pytest.mark.slow
def test_without_the_bounded_choice_export_raises():
    """The control: the same rows with the new step a no-op raise exactly as main did -- the test can fail."""
    _j, xml, raised = _decide("no_bounded_choice")
    assert xml is None and raised and "choose_signed_spelling" in raised and NOTE in raised, raised


@pytest.mark.slow
def test_switch_off_files_no_narrowing_and_exports():
    """`OMR_SIGNED_SPELLING_FIRST=0`: no open spelling is filed, nothing for the new step to choose; the key's spelling stands (as before 2.669)."""
    j, xml, raised = _decide("switch_off")
    assert raised is None and xml
    v = _standing(j, "accidental", NOTE)
    assert v["outcome"] == "decided" and v["decider"] == "respell_accidental" and v["value"] == "b", v
    assert not [w for w in j["verdicts"] if w.get("decider") == "infer:choose_signed_spelling"]


# ── fast: the step's bound, by arithmetic (no page) ──

def test_nothing_filed_returns_the_report_untouched():
    """Where the bounded pass filed no narrowing the step runs no rule and creates no report: a page without one is unchanged in every byte."""
    rep = infer.Report()
    assert infer.choose_after_bounded_evaluate(None, (), rep) is rep and rep.reach == {} and rep.inferred == []
    assert infer.choose_after_bounded_evaluate(None, (), None) is None


def test_only_the_signed_spelling_rule_is_asked_again():
    """The step is bounded to the rules that declare it; two (2.669 rule 1; 2.751, the sign level with a chord's note, whose
    narrowing the bounded pass files over a key INFER filled -- Litolff p10, Bassoon). A new declaration is a decision, made here on purpose."""
    infer._ensure_rules()
    assert [r.inference.value for r in infer.RULES if r.after_bounded_evaluate] == ["choose_signed_spelling", "choose_sign_at_notes_height"]
