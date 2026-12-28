"""ROADMAP 2.603 round 5 -- a head the page's own picture found is a CANDIDATE: it never takes, hides or marks ink another reader owns,
and a candidate ADJUDICATE refuses leaves the bar as it was (STAGED, `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, ON by default since 2026-12-20).

The landing read's two side effects on Brahms p19, where the switch gained no note, each a control from the REAL page:

* (A) bar 118, the low D's printed FLAT (`fixtures/flat_at_a_found_head_2603r5_brahms_p19.npz`: the cell's own erased and raw rasters,
  re-cut from the master cell map, and the boxes the record held there). A candidate was found at the flat's bowl. In GATHER it stood in
  the accidental family's blocked heads, so the bowl's strokes were withheld from the flat: the flat's extent shrank to its upright, its
  staff position moved two steps up (3.96 -> 1.83), its owner abstained, and the D was written plain with no flat. The candidate itself
  was refused (`claimed_by:accidental`) -- too late. Fixed: a found head blocks no accidental stroke (`gather.gather_accidental_family`);
  the stroke map's cut at its box stays (the NEVER: Litolff p11 bar 210, a natural that reads natural only with that cut).
* (B) bar 123, a Bassoon bar of two rests and a dotted F (`fixtures/found_head_at_a_rest_2603r5_brahms_p19.json.gz`: the record rows the
  ON gather read there, cut to the cell and closed over every row they name). A candidate was found at the quarter rest's tail and refused
  (`claimed_by:rest`), yet it stood in `Q.EVENT` as a head of this staff, so `Q.VOICES` kept a second stream holding only the shared rests
  (`export._recorded_voice_split` writes a stream of another staff's heads as no voice, never one of this staff's) and the F was written
  in voice 2, the bar red. Fixed: a refused found head takes no part in `Q.EVENT` (`rhythm.adjudicate_event`).

Each is shown failing with the fix taken away: the candidate unmarked (as the unfixed tree saw it), the refused-found rule disarmed.
"""
import gzip
import json
import pathlib
import types

import numpy as np

from tools.omr.staged import gather as G
from tools.omr.staged import page_own_hollow_heads as POH
from tools.omr.staged.record import Log, Q, Subject
from tools.omr.template_matcher import SymbolDetection

FIX = pathlib.Path(__file__).parent / "fixtures"
FLAT = FIX / "flat_at_a_found_head_2603r5_brahms_p19.npz"
REST = FIX / "found_head_at_a_rest_2603r5_brahms_p19.json.gz"


# ─────────────────────────── (A) the flat's bowl ───────────────────────────

def _accidental_row(fix: pathlib.Path, page: int, key: tuple, acc: int, with_found: bool, mark: bool):
    """The cell's stroke map, accidental family and the accidental `acc`'s staff-position row, as GATHER files them, from the real cell."""
    z = np.load(fix)
    boxes = json.loads(str(z["boxes"]))
    c = types.SimpleNamespace(page_index=page, staff_index=0, measure_index=key[2], image_no_staff=z["image_no_staff"], binary=z["binary"],
                              staff_line_ys_canonical=[float(v) for v in z["lines"]], upscale_factor=float(z["upscale"]),
                              bbox_page_px=[float(v) for v in z["bbox"]])
    local = {0: (key[0], key[1])}
    dets = []
    for _i, name, x, y, w, h, conf, cat, src in boxes:
        if src == POH.SOURCE and not with_found:
            continue
        d = SymbolDetection(cell=c, smufl_name=name, category=cat, x_canonical=x, y_canonical=y, width_canonical=w,
                            height_canonical=h, confidence=conf)
        if src == POH.SOURCE and mark:
            POH.mark_found(d)
        dets.append(d)
    sub = "cell/%d/%d/%d/%d" % ((page,) + tuple(key))
    det = {sub: dets}
    log = Log()
    sc = G.gather_stroke_map(log, [c], local, detections=det)
    G.gather_accidental_family([c], local, det, sc)
    d = dets[acc]
    assert d.smufl_name.startswith("accidental")
    if not G.file_accidental_position(log, c, Subject.from_key(sub), acc, d):
        return None
    row = [r for r in log._obs.values() if r.quantity == Q.ACCIDENTAL_STAFF_POSITION][0]
    fam = d.accidental_family
    # the reading: where it stands, its extent, what it is (the stroke ordinals it holds are numbering, not reading)
    return round(float(row.value), 3), [float(v) for v in fam["box"]], fam["type"], (row.detail or {}).get("alteration")


def _flat(with_found: bool, mark: bool):
    return _accidental_row(FLAT, 19, (0, 13, 4), 1, with_found, mark)


def test_the_flat_without_the_candidate_stands_on_the_ds_line():
    pos, box, _type, alt = _flat(with_found=False, mark=False)
    assert round(pos) == 4 and alt == "b"           # the D3's line: the flat alters the low D
    assert box == [88.0, 400.0, 194.0, 687.0]       # the flat's whole ink, upright and bowl


def test_a_found_head_at_the_flats_bowl_takes_none_of_the_flat():
    assert _flat(with_found=True, mark=True) == _flat(with_found=False, mark=False)


def test_CONTROL_a_candidate_read_as_a_head_cuts_the_bowl_from_the_flat():
    """What the unfixed tree did (the landing read's ON row, exactly): the candidate is a head like any other, the bowl's strokes are
    blocked, the flat shrinks to its upright and moves two steps up."""
    pos, box, _type, _alt = _flat(with_found=True, mark=False)
    assert pos == 1.833 and box == [88.0, 400.0, 119.0, 538.0]


NATURAL = FIX / "natural_beside_found_heads_2603r5_litolff_p11.npz"


def test_NEVER_a_natural_beside_two_found_heads_still_reads_natural():
    """Litolff p11 bar 210 (the print: a natural, then two half notes the detector never boxed, both found): the stroke map parts the heads'
    ink from the natural's at their boundary, as for any head, so the natural reads natural -- the round keeps that cut. With the found heads
    taken away entirely (no cut either) the same box reads nothing: the cut is what the natural needs, and the fix must not remove it."""
    fixed = _accidental_row(NATURAL, 11, (0, 1, 8), 4, with_found=True, mark=True)
    assert fixed is not None and fixed[2] == "natural" and fixed[3] == "natural"
    assert fixed == _accidental_row(NATURAL, 11, (0, 1, 8), 4, with_found=True, mark=False)
    assert _accidental_row(NATURAL, 11, (0, 1, 8), 4, with_found=False, mark=False) is None


def test_only_a_marked_detection_is_found():
    d = types.SimpleNamespace()
    assert not POH.is_found(d)
    POH.mark_found(d)
    assert POH.is_found(d)


# ─────────────────────────── (B) the rest's tail ───────────────────────────

CELL = "19/0/4/9"


def _rest_bar(monkeypatch, disarm: bool = False):
    from tools.omr.staged import export as E
    from tools.omr.staged.review import rerun as RR
    from tools.omr.staged.adjudicators import rhythm
    monkeypatch.setenv(POH.ENV, "1")
    if disarm:
        monkeypatch.setattr(rhythm, "_PAGE_OWN_HOLLOW_SOURCE", "no_such_source")
    from tools.omr.staged import note_stems as NS
    fx = json.loads(gzip.decompress(REST.read_bytes()))
    rec = fx["record"]
    log, _ = RR.rebuild_gather(rec)
    if NS.enabled():
        # ROADMAP 2.687 round 5: with move 1 on, GATHER files the page's note stems here too -- the rows `note_stems.file_page` filed on this
        # rebuilt log and the page's own 600 dpi render, kept beside the record (`note_stems_move_1`) and filed again in their order; unset,
        # none are filed, as before
        for o in fx["note_stems_move_1"]["observations"]:
            got = log.observe(Subject.from_key(o["subject"]), o["quantity"], o["value"], reader=o["reader"], frame=o["frame"], score=o.get("score"),
                              **(o.get("detail") or {}))
            assert got.id == o["id"], (got.id, o["id"])
    RR.run_stages(log)
    res = {"record": log.to_json(), "summary": log.summary()}
    vs = {(v["subject"], v["quantity"]): v for v in res["record"]["verdicts"]}
    xml, _ = E.to_musicxml(res)
    import re
    bars = re.findall(r"<measure number=\"[^\"]+\"[^>]*>.*?</measure>", xml, re.S)
    bar = [b for b in bars if "dot/" in b and "<step>F</step>" in b and "<rest/>" in b][0]
    return vs, bar


def test_a_refused_found_head_takes_no_part_in_the_bars_events(monkeypatch):
    vs, bar = _rest_bar(monkeypatch)
    assert vs[("glyph/%s/16" % CELL, "notehead_is_not_a_notehead")]["reason"] == "claimed_by:rest"     # the candidate IS refused
    events = vs[("cell/" + CELL, "event")]["value"]["events"]
    assert not any(16 in e["glyphs"] for e in events)
    from tools.omr.staged import note_stems as NS
    # as with the candidate gone: the box join splits the cell's streams by the box stems' directions (the second stream holds only shared
    # rests and another staff's head, and is written as no voice); the ink join (2.687 move 2, the stems read from the page) leaves one
    assert vs[("cell/" + CELL, "voices")]["value"]["voices"] == ([[1, 4, 6, 8, 13, 15]] if NS.enabled() and NS.join_enabled()
                                                                 else [[4, 6, 15], [1, 4, 6, 8, 13]])
    assert "<backup>" not in bar and "<voice>2</voice>" not in bar      # one voice: two rests and the dotted F, as printed
    assert 'color="#1F6FEB"' not in bar


def test_CONTROL_with_the_rule_disarmed_the_refused_candidate_makes_a_phantom_voice(monkeypatch):
    vs, bar = _rest_bar(monkeypatch, disarm=True)
    events = vs[("cell/" + CELL, "event")]["value"]["events"]
    assert any(16 in e["glyphs"] for e in events)
    from tools.omr.staged import note_stems as NS
    if NS.enabled() and NS.join_enabled():
        # ROADMAP 2.687: on the ink join the candidate's event splits no stream here (the stems read from the page leave one), so the phantom
        # voice is not written either way -- the control is the event above
        return
    assert "<backup>" in bar and "<voice>2</voice>" in bar
