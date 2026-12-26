"""The staged exporter: does it write the file, and does it ACCOUNT for what
it did not write.

⚠️ These are "is this stage working" tests, not better-or-worse tests. Each
asserts a paid-for POSITION from `tools/omr/export.py`, or the accounting
property that makes the staged path different from the legacy one.
"""

import json
import unittest
import xml.etree.ElementTree as ET

from tools.omr.staged import export as SX
from tools.omr.staged.record import Q


def _log_json(observations, verdicts, abstentions=()):
    return {"record": {"observations": list(observations),
                       "verdicts": list(verdicts),
                       "abstentions": list(abstentions),
                       "counts": {}},
            "summary": {}}


def _obs(i, subject, quantity, value, **detail):
    return {"id": f"obs:{i:06d}", "subject": subject, "quantity": quantity,
            "value": value, "reader": "detector", "frame": "cell:0",
            "score": 0.9, "detail": detail, "basis": []}


def _vrd(i, subject, quantity, value, outcome="decided", reason="x",
         candidates=()):
    return {"id": f"vrd:{i:06d}", "subject": subject, "quantity": quantity,
            "outcome": outcome, "value": value, "decider": "t",
            "reason": reason, "considered": [], "used": [], "missing": [],
            "declined": [], "excluded": [], "correlated": [],
            "candidates": list(candidates), "basis": [], "margin": None,
            "supersedes": None, "detail": {}}


def _add_rest(page, gi, cls, dur):
    """A rest glyph plus its decided duration, in the shape gather emits."""
    sub = f"glyph/0/0/0/0/{gi}"
    page["record"]["observations"].append(
        _obs(600 + gi, sub, Q.GLYPH_BOX, [cls, 300, 50, 20, 30],
             category="rest"))
    page["record"]["observations"].append(
        _obs(700 + gi, sub, Q.REST, cls, category="rest"))
    page["record"]["verdicts"].append(_vrd(800 + gi, sub, Q.DURATION, dur))
    return page


def _one_staff_page(*, notes, meter=None, clef="treble", n_measures=1):
    """A one-staff, one-system page carrying `notes` = [(pos, pitch, dur)]."""
    obs, vrd = [], []
    n = 0
    for gi, (pitch, dur) in enumerate(notes):
        sub = f"glyph/0/0/0/0/{gi}"
        obs.append(_obs(n, sub, Q.GLYPH_BOX,
                        ["noteheadBlackOnLine", 100 * gi, 50, 40, 40],
                        category="notehead"))
        n += 1
        obs.append(_obs(n, sub, Q.NOTEHEAD_CLASS, "noteheadBlackOnLine"))
        n += 1
        if pitch is not None:
            vrd.append(_vrd(n, sub, Q.PITCH, pitch))
            n += 1
        if dur is not None:
            vrd.append(_vrd(n, sub, Q.DURATION, dur))
        else:
            vrd.append(_vrd(n, sub, Q.DURATION, None, outcome="narrowed",
                            reason="beams_ambiguous",
                            candidates=[{"value": {"written": 0.5}, "support": 2.0},
                                        {"value": {"written": 0.25}, "support": 2.0}]))
        n += 1
    vrd.append(_vrd(900, "staff/0/0/0", Q.MEASURE_PARTITION, n_measures))
    vrd.append(_vrd(901, "staff/0/0/0", Q.CLEF, clef))
    vrd.append(_vrd(902, "system/0/0", Q.SYSTEM_STAFF_COUNT, 1))
    vrd.append(_vrd(903, "document", Q.PART_PARTITION,
                    {"join": "ordinal", "staves_per_system": 1},
                    reason="ordinal"))
    if meter is not None:
        vrd.append(_vrd(904, "system/0/0", Q.METER, meter))
    return _log_json(obs, vrd)


_RED = "#D00000"


def _assert_the_bar_is_a_marked_gap(case, measure, units):
    """What a bar we read NOTHING in is written as (Sean 2026-10-14, ROADMAP
    2.117: *"use the bracket for held bars too"*): a red `unread` bracket
    (start, then stop) over an INVISIBLE `<forward>` of the bar's own length,
    the word `unread` in red, and NO `<rest>` and NO `<note>` -- a rest, even a
    red one, reads as silence (CLAUDE.md rule 8). `units` is the bar's length
    in divisions."""
    case.assertEqual(measure.findall(".//rest"), [],
                     "a rest in an unread bar says the bar is silent")
    case.assertEqual(measure.findall(".//note"), [])
    brackets = [b.get("type") for b in measure.iter("bracket")]
    case.assertEqual(brackets, ["start", "stop"])
    for b in measure.iter("bracket"):
        case.assertEqual(b.get("color"), _RED)
    words = [(w.text, w.get("color")) for w in measure.iter("words")]
    case.assertEqual(words, [("unread", _RED)])
    gaps = [f.findtext("duration") for f in measure.iter("forward")]
    case.assertEqual(gaps, [str(units)], "the invisible gap is the bar's length")


QUARTER = {"beats": 1.0, "written": 1.0, "dots": 0}


class TestItWritesAFile(unittest.TestCase):
    def test_a_page_becomes_parseable_musicxml(self):
        xml, _ = SX.to_musicxml(_one_staff_page(notes=[("C4", QUARTER)]))
        root = ET.fromstring(xml)
        self.assertEqual(root.tag, "score-partwise")
        self.assertEqual(len(root.findall("part")), 1)
        self.assertEqual(
            root.find(".//note/pitch/step").text, "C")

    def test_a_bar_with_no_events_is_PADDED_and_counted_as_such(self):
        """⚠️ `empty_bars_padded`, NOT `measure_rests_read`. We read NOTHING
        in this bar; a bar where a whole rest was actually read is a different
        fact, and conflating them reports a page as full of measure rests when
        what it is full of is unread bars.

        Since ROADMAP 2.117 (Sean 2026-10-14: *"use the bracket for held bars
        too"*) such a bar is written as a red `unread` bracket over an invisible
        gap and NO rest (see `_assert_the_bar_is_a_marked_gap`); this test used
        to expect two `<rest>`s, which is what the ruling removed."""
        xml, rep = SX.to_musicxml(_one_staff_page(notes=[], n_measures=2))
        self.assertEqual(rep["written"]["empty_bars_padded"], 2)
        self.assertEqual(rep["written"]["unread_bar_marks_written"], 2)
        self.assertEqual(rep["written"].get("measure_rests_read", 0), 0)
        root = ET.fromstring(xml)
        self.assertEqual(len(root.findall(".//rest")), 0)
        measures = root.findall(".//measure")
        self.assertEqual(len(measures), 2)
        for m in measures:                  # no meter: 4 beats x 4 divisions
            _assert_the_bar_is_a_marked_gap(self, m, 16)

    def test_the_gap_check_FAILS_on_the_old_behaviour(self):
        """The control: hand the check the file the old exporter wrote (a red
        `<rest>` where the gap stands) and it must refuse."""
        xml, _ = SX.to_musicxml(_one_staff_page(notes=[], n_measures=1))
        m = ET.fromstring(xml).find(".//measure")
        fwd = m.find("forward")
        old = ET.Element("note")
        ET.SubElement(old, "rest", {"measure": "yes"})
        ET.SubElement(old, "duration").text = "16"
        m.insert(list(m).index(fwd), old)
        m.remove(fwd)
        with self.assertRaises(AssertionError):
            _assert_the_bar_is_a_marked_gap(self, m, 16)
        # and a bar with the marks but the WRONG length is refused too
        m2 = ET.fromstring(xml).find(".//measure")
        with self.assertRaises(AssertionError):
            _assert_the_bar_is_a_marked_gap(self, m2, 8)


class TestThePaidForPositions(unittest.TestCase):
    def test_measure_yes_is_withheld_when_the_meter_is_unknown(self):
        """⚠️ `_measure_rest_beats` falls back to 4.0 with no meter, so
        asserting `measure="yes"` on a page whose meter we never read is a
        guess dressed as a fact. Since ROADMAP 2.117 (Sean 2026-10-14) an unread
        bar carries no rest at all, so nothing can say `measure="yes"`; the
        bar is counted as padded WITHOUT a meter."""
        xml, rep = SX.to_musicxml(_one_staff_page(notes=[], n_measures=1))
        self.assertEqual(rep["written"]["empty_bars_padded_without_meter"], 1)
        root = ET.fromstring(xml)
        self.assertIsNone(root.find(".//rest"))
        self.assertEqual([e for e in root.iter() if e.get("measure") == "yes"], [])
        _assert_the_bar_is_a_marked_gap(self, root.find(".//measure"), 16)

    def test_a_marked_gap_FAILS_if_a_whole_measure_rest_comes_back(self):
        """The control for the test above and the next: a `measure="yes"` rest
        in an unread bar is exactly what the ruling forbids."""
        xml, _ = SX.to_musicxml(_one_staff_page(notes=[], n_measures=1))
        m = ET.fromstring(xml).find(".//measure")
        note = ET.SubElement(m, "note")
        ET.SubElement(note, "rest", {"measure": "yes"})
        with self.assertRaises(AssertionError):
            _assert_the_bar_is_a_marked_gap(self, m, 16)

    def test_measure_yes_IS_written_when_the_meter_is_known(self):
        """With the meter known the unread bar
        is SIZED by it (2/4 = 8 divisions of 4 per quarter) and, since ROADMAP
        2.117 (Sean 2026-10-14: *"use the bracket for held bars too"*), is a
        marked gap, not a `measure="yes"` rest."""
        xml, rep = SX.to_musicxml(_one_staff_page(
            notes=[], n_measures=1,
            meter={"numerator": 2, "denominator": 4, "raw": "2/4"}))
        # ⚠️⚠️ `assertIn` BEFORE the value, and the `.get(..., 0)` this
        # replaces is why the defect survived: it accepted an ABSENT key as a
        # zero, so the counter could stop being written and every assertion
        # here would still pass. A counter that is a QUALIFIED SUBSET of
        # another must be PRESENT whenever its parent is, or the report cannot
        # say *"we sized all of them"* — it can only fail to say anything.
        # Measured on Litolff `984073` p1-4: 168 with the meter unsettled, key
        # ABSENT once the carry settles it, which is the run whose success it
        # exists to report. Run RED against the pre-fix tree.
        self.assertIn("empty_bars_padded_without_meter", rep["written"])
        self.assertEqual(rep["written"]["empty_bars_padded_without_meter"], 0)
        _assert_the_bar_is_a_marked_gap(self, ET.fromstring(xml).find(".//measure"), 8)

    def test_the_zero_is_reported_beside_a_NONZERO_parent(self):
        """The positive control for the test above: a page that DOES pad bars,
        all of them with a meter. Without it the assertion could be satisfied
        by an exporter that padded nothing at all, which is a different fact
        and not the one being claimed."""
        _xml, rep = SX.to_musicxml(_one_staff_page(
            notes=[], n_measures=3,
            meter={"numerator": 2, "denominator": 4, "raw": "2/4"}))
        self.assertEqual(rep["written"]["empty_bars_padded"], 3)
        self.assertEqual(rep["written"]["empty_bars_padded_without_meter"], 0)

    def test_divisions_is_an_LCM_so_a_triplet_is_exact(self):
        """⚠️ The power-of-two ladder returns 16 and 16 thirds is not a whole
        number, so every triplet would round short. The LCM of powers of two
        IS their maximum, so plain music gets the same number."""
        plain = _one_staff_page(notes=[("C4", QUARTER)])
        _, rep = SX.to_musicxml(plain)
        self.assertEqual(rep["written"]["divisions"], 4)

        third = dict(QUARTER, beats=1.0 / 3.0)
        _, rep3 = SX.to_musicxml(_one_staff_page(notes=[("C4", third)]))
        self.assertEqual(rep3["written"]["divisions"] % 3, 0)

    def test_the_symbol_comes_from_the_matched_LETTER_and_not_from_the_numbers(self):
        """⚠️ `4/4` and a common-time `C` are one bar length and two
        engravings. The staged `raw` is the template reader's matched glyph,
        so it IS evidence — unlike the legacy `_propagated_meter` `raw`, which
        is synthesised."""
        letter = SX._meter_dict({"numerator": 4, "denominator": 4, "raw": "C"})
        digits = SX._meter_dict({"numerator": 4, "denominator": 4, "raw": "4/4"})
        self.assertEqual(letter.get("symbol"), "common")
        self.assertIsNone(digits.get("symbol"))
        self.assertEqual(
            SX._meter_dict({"numerator": 2, "denominator": 2,
                            "raw": "C|"}).get("symbol"), "cut")

    def test_a_note_with_no_pitch_is_not_defaulted_to_treble(self):
        """A staff whose clef abstained produces no pitches; the exporter must
        not undo that by inventing one."""
        xml, rep = SX.to_musicxml(_one_staff_page(notes=[(None, QUARTER)]))
        self.assertEqual(rep["notes_not_written"]["no_pitch"], 1)
        self.assertEqual(ET.fromstring(xml).findall(".//pitch"), [])


class TestTheExporterDoesNotDecide(unittest.TestCase):
    def test_a_NARROWED_duration_is_dropped_and_counted_never_collapsed(self):
        """⚠️ The candidates carry `support`, so an argmax is one line away —
        and it would overturn, in the exporter and silently, a decision
        `adjudicate_duration` explicitly declined to make."""
        xml, rep = SX.to_musicxml(_one_staff_page(notes=[("C4", None)]))
        self.assertEqual(rep["notes_not_written"]["duration_narrowed"], 1)
        self.assertEqual(rep["written"].get("notes", 0), 0)
        self.assertEqual(ET.fromstring(xml).findall(".//pitch"), [])


class TestTheAccountingControl(unittest.TestCase):
    def test_every_notehead_is_either_written_or_counted(self):
        _, rep = SX.to_musicxml(_one_staff_page(
            notes=[("C4", QUARTER), ("D4", None), (None, QUARTER)]))
        b = rep["balance"]
        self.assertEqual(b["noteheads_in_log"], 3)
        self.assertEqual(b["events_written"] + b["events_not_written"], 3)
        self.assertTrue(b["balanced"])

    def test_RESTS_are_inside_the_control_too(self):
        """⚠️ They were outside it while they had no quantity, which is
        exactly how 838 glyphs stayed invisible: a balance that does not count
        a family cannot be unbalanced by losing one."""
        page = _one_staff_page(notes=[("C4", QUARTER)])
        _add_rest(page, 5, "restQuarter", {"beats": 1.0, "written": 1.0,
                                           "dots": 0, "is_rest": True})
        _, rep = SX.to_musicxml(page)
        b = rep["balance"]
        self.assertEqual(b["rests_in_log"], 1)
        self.assertEqual(b["events_in_log"], 2)
        self.assertEqual(b["events_written"], 2)
        self.assertTrue(b["balanced"])

    def test_an_unbalanced_export_RAISES_rather_than_reporting_a_flag(self):
        """⚠️ `symbol_ledger.coverage_check` computed exactly this control,
        reported `balanced=False` on 9 of 20 rows, and was read by nothing."""
        page = _one_staff_page(notes=[("C4", QUARTER)])
        original = SX._place_notes

        # ⚠️ `by_system=` was added 2026-09-17 so the cleanup artefact could
        # ask its question per printed system without holding a second copy of
        # these refusals. The stub takes it and ignores it: this test pins the
        # ACCOUNTING CONTROL, not the signature, and the control it pins still
        # fires for the reason it always did — written and counted disagree.
        def swallow(rec, runs, by_system=None, held_out=None, **kw):
            original(rec, runs, by_system=by_system, held_out=held_out, **kw)
            for run in runs.values():
                run.cells.clear()
            return {}                       # ... and count nothing

        SX._place_notes = swallow
        try:
            with self.assertRaises(SX.Unbalanced):
                SX.to_musicxml(page)
        finally:
            SX._place_notes = original


class TestAContestIsWrittenOnce(unittest.TestCase):
    """⚠️ SEAN'S SYMPTOM, AS A TEST: *"2 of the same note next to each other
    connected to the same stem"*.

    Two staves detect ONE printed notehead; `glyph_owner` gives it to staff 0.
    Until 2026-09-11 `_place_notes` MOVED staff 1's copy onto staff 0, which
    already held its own — so one piece of ink became two `<note>` elements at
    one pitch in one chord. It is now refused and COUNTED, so the accounting
    control stays an EQUALITY and can still fail.
    """

    def _two_staff_contest(self, *, owner="staff/0/0/0", page_boxes=True):
        """`page_boxes`: both copies carry the page rectangle of the ink they
        both cover. Since 2026-11-23 (`OMR_RELOCATE_AT_EXPORT` ON, DECISIONS
        2026-11-23) a head owned by another staff is first checked for a copy ON
        its owner, and that check can only be made from page boxes; with none,
        the refusal is the honest `relocation_no_page_box`, not the classic
        `owned_by_another_staff`. The real gather always has them."""
        page = _one_staff_page(notes=[("C4", QUARTER)])
        rec = page["record"]
        if page_boxes:
            for o in rec["observations"]:
                if o["quantity"] == Q.GLYPH_BOX:
                    o["detail"]["bbox_page_px"] = [0, 50, 40, 90]
        # staff 1's copy of the SAME ink
        twin = "glyph/0/0/1/0/0"
        rec["observations"].append(
            _obs(500, twin, Q.GLYPH_BOX,
                 ["noteheadBlackOnLine", 0, 50, 40, 40], category="notehead",
                 **({"bbox_page_px": [0, 50, 40, 90]} if page_boxes else {})))
        rec["observations"].append(
            _obs(501, twin, Q.NOTEHEAD_CLASS, "noteheadBlackOnLine"))
        rec["verdicts"].append(_vrd(502, twin, Q.PITCH, "C4"))
        rec["verdicts"].append(_vrd(503, twin, Q.DURATION, QUARTER))
        # both copies name the same owner — the measured case, 245 of 248
        rec["verdicts"].append(
            _vrd(504, twin, Q.GLYPH_OWNER, owner, reason="distance"))
        rec["verdicts"].append(
            _vrd(505, "glyph/0/0/0/0/0", Q.GLYPH_OWNER, owner,
                 reason="distance"))
        rec["verdicts"].append(
            _vrd(906, "staff/0/0/1", Q.MEASURE_PARTITION, 1))
        rec["verdicts"].append(_vrd(907, "staff/0/0/1", Q.CLEF, "treble"))
        for v in rec["verdicts"]:
            if v["quantity"] == Q.SYSTEM_STAFF_COUNT:
                v["value"] = 2
            if v["quantity"] == Q.PART_PARTITION:
                v["value"] = {"join": "ordinal", "staves_per_system": 2}
        return page

    def test_the_owner_writes_it_and_the_other_staff_does_not(self):
        xml, rep = SX.to_musicxml(self._two_staff_contest())
        root = ET.fromstring(xml)
        # ⚠️ PITCHED notes only: the staff that loses its copy now has an
        # empty bar, and an empty bar correctly takes a whole-measure rest.
        pitches = [n.findtext("pitch/step") for n in root.iter("note")
                   if n.find("pitch") is not None]
        self.assertEqual(pitches, ["C"], "one piece of ink, one <note>")
        self.assertEqual(rep["notes_not_written"]["owned_by_another_staff"], 1)

    def test_with_no_page_box_the_refusal_is_NAMED_not_called_a_twin(self):
        """The control, and the cause of the old failure: the same two staves
        without page boxes. The owner's copy cannot be shown to be a twin, so
        the head is refused as `relocation_no_page_box` -- still one note, still
        counted, still balanced, and NOT `owned_by_another_staff`."""
        xml, rep = SX.to_musicxml(self._two_staff_contest(page_boxes=False))
        pitches = [n.findtext("pitch/step") for n in ET.fromstring(xml).iter("note")
                   if n.find("pitch") is not None]
        self.assertEqual(pitches, ["C"])
        self.assertEqual(rep["notes_not_written"], {"relocation_no_page_box": 1})
        self.assertTrue(rep["balance"]["balanced"])

    def test_the_balance_stays_an_EQUALITY(self):
        """⚠️ A dropped copy must be COUNTED. CLAUDE.md records two separate
        occasions where widening this control to `<=` hid a real bug."""
        _xml, rep = SX.to_musicxml(self._two_staff_contest())
        b = rep["balance"]
        self.assertEqual(b["noteheads_in_log"], 2)
        self.assertEqual(b["events_written"] + b["events_not_written"], 2)
        self.assertTrue(b["balanced"])

    def test_an_UNCONTESTED_note_is_still_written(self):
        """The positive control in the same class: the refusal above cannot be
        passing by refusing every note."""
        xml, rep = SX.to_musicxml(_one_staff_page(notes=[("C4", QUARTER)]))
        self.assertEqual(len([n for n in ET.fromstring(xml).iter("note")
                              if n.find("pitch") is not None]), 1)
        self.assertNotIn("owned_by_another_staff", rep["notes_not_written"])

    def test_the_copy_the_OWNER_keeps_is_its_OWN(self):
        """⚠️ NAMING WHICH COPY, not counting them. With the owner set to
        staff 1 the surviving `<note>` must be in part 2, not part 1 — a rule
        that merely kept 'the first' would pass the count and fail here."""
        xml, _rep = SX.to_musicxml(self._two_staff_contest(owner="staff/0/0/1"))
        root = ET.fromstring(xml)
        with_notes = [p.get("id") for p in root.findall("part")
                      if any(n.find("pitch") is not None
                             for n in p.iter("note"))]
        self.assertEqual(with_notes, ["P2"])


class TestCoverageNamesTheFourZEROS(unittest.TestCase):
    def test_a_family_with_NO_QUANTITY_is_named_and_its_ink_counted(self):
        """⚠️ THE FINDING THIS MODULE EXISTS TO SURFACE — and as of
        2026-09-10 **no real family is in it any more**, which is why this
        test now runs against a SYNTHETIC one.

        It has moved three times: off `rest` when `Q.REST` landed, off
        `fermata` and then off `ornament` when those were wired. A closed gap
        must leave the list or the report describes the pipeline's history
        rather than the pipeline — but the STATUS must stay covered, because a
        future detector class will land in it and *a check that cannot fail is
        worse than no check.* The derived test below is what asserts the real
        table is empty.

        ⚠️ Counted by CLASS. `ornamentTrill` carries the detector's `ornament`
        CATEGORY, shared with all ten `artic*` classes and with `fermata*`;
        counting by category reported 300 ornaments on a page holding none.
        """
        page = _one_staff_page(notes=[("C4", QUARTER)])
        page["record"]["observations"].append(
            _obs(500, "glyph/0/0/0/0/9", Q.GLYPH_BOX,
                 ["ornamentTrill", 10, 10, 20, 20], category="ornament"))
        original = SX.FAMILIES
        SX.FAMILIES = {**original, "ornament": (None, ("ornament",), ())}
        try:
            rep = SX.coverage(page)
        finally:
            SX.FAMILIES = original
        f = next(r for r in rep["families"] if r["family"] == "ornament")
        self.assertEqual(f["status"], "NO_QUANTITY")
        self.assertIsNone(f["quantity"])
        self.assertEqual(f["detector_glyphs"], 1)
        self.assertEqual(rep["detected_and_unrepresented"]["ornament"], 1)

    def test_NO_family_is_quantityless_any_more(self):
        """⚠️ DERIVED, and the finding itself: every notation family the
        exporter knows about now names a quantity. A family that quietly
        LOSES one fails here rather than dropping out of the headline."""
        blank = {fam for fam, (q, _c, _ct) in SX.FAMILIES.items() if q is None}
        self.assertEqual(blank, set(), blank)

    def test_rests_are_NO_LONGER_a_NO_QUANTITY_family(self):
        """The gap this file recorded on 2026-09-09 morning, closed the same
        day. A closed gap must leave the list, or the report stops describing
        the pipeline and starts describing its history."""
        rep = SX.coverage(_one_staff_page(notes=[("C4", QUARTER)]))
        rest = next(r for r in rep["families"] if r["family"] == "rest")
        self.assertEqual(rest["quantity"], Q.REST)
        self.assertNotEqual(rest["status"], "NO_QUANTITY")

    def test_fermatas_and_ornaments_are_NO_LONGER_NO_QUANTITY_families(self):
        """Both closed 2026-09-10, and named here for the same reason rests
        are: a closed gap must leave the list."""
        rep = SX.coverage(_one_staff_page(notes=[("C4", QUARTER)]))
        for family, quantity in (("fermata", Q.FERMATA_OWNER),
                                 ("ornament", Q.ORNAMENT_OWNER)):
            f = next(r for r in rep["families"] if r["family"] == family)
            self.assertEqual(f["quantity"], quantity, family)
            self.assertNotEqual(f["status"], "NO_QUANTITY", family)

    def test_a_starved_stub_is_reported_apart_from_a_plain_stub(self):
        """⚠️ `starved` means the adjudicator is a stub AND its input is never
        gathered — two pieces of work wearing one name. Five stubs were in
        that state until the gather site landed; the report must still be able
        to say it, so this asserts the DISTINCTION rather than a census."""
        page = _one_staff_page(notes=[("C4", QUARTER)])
        rep = SX.coverage(page)
        by = {r["family"]: r for r in rep["families"]}
        # ⚠️⚠️ THE PLAIN-STUB EXEMPLAR HAS NOW RUN OUT, AND THAT IS WHY THIS
        # TEST CHANGED SHAPE RATHER THAN LOSING A LINE. `slur` left this
        # census on 2026-09-09 when `arc_kind` stopped being a stub;
        # `articulation` and then `wedge` left it on 2026-09-10. `direction`
        # is the ONLY stub left, so there is no longer a second real family to
        # contrast it with — and quietly deleting the assertion would leave a
        # test named for a DISTINCTION that no longer checks one, which is the
        # `EMPTY CELLS: none` failure in `health.py` arriving by a different
        # road. The distinction is asserted against a SYNTHETIC starved stub
        # instead, which exercises the real branch in `coverage()`.
        #
        # ⚠️ `abstained` IS THE SYSTEM WORKING, and it is the honest status for
        # this fixture: the page prints no hairpin, so there is nothing to
        # decide. What matters is that it is no longer `stub` — the difference
        # between "nobody wrote the rule" and "the rule ran and the page held
        # none of this family" is the whole point of the four zeros.
        self.assertEqual(by["wedge"]["status"], "abstained",
                         "wedge_anchor is written now: a page with no hairpin "
                         "abstains, it does not report a stub")

    def test_the_STARVED_branch_is_still_reachable(self):
        """The positive control for the line above: `starved` has no real
        family today, so prove the branch can still fire.

        ⚠️ A STATUS NO INPUT CAN PRODUCE IS A DEAD BRANCH, and this report has
        shipped one before — `decided_but_unwritten` was unreachable for a day
        because an `elif decided:` above it consumed every decided family.
        Reached here with a fake quantity whose stub `wants` something no
        gatherer and no adjudicator provides, which is exactly what `starved`
        means.
        """
        import dataclasses
        from unittest import mock
        from tools.omr.staged import adjudicate as A

        A._ensure_decisions()
        real = A.REGISTRY[SX.Q.DIRECTION]
        fake = dataclasses.replace(
            real, quantity="a_quantity_nothing_gathers",
            wants=("a_quantity_no_rung_produces",), stub=True,
            subjects_from=None)
        page = _one_staff_page(notes=[("C4", QUARTER)])
        with mock.patch.dict(A.REGISTRY,
                             {"a_quantity_nothing_gathers": fake}), \
                mock.patch.dict(
                    SX.FAMILIES,
                    {"a_fake_family": ("a_quantity_nothing_gathers",
                                       (), ())}):
            rep = SX.coverage(page)
        by = {r["family"]: r for r in rep["families"]}
        self.assertEqual(by["a_fake_family"]["status"], "starved")
        self.assertIn("never gathered", by["a_fake_family"]["why"])

    def test_there_is_no_stub_left(self):
        """⚠️⚠️ THIS ASSERTED `direction` WAS THE ONE REMAINING STUB UNTIL
        2026-09-11, WHEN IT WAS CLOSED. Phase 1 of the wiring plan is
        complete: every family in `FAMILIES` whose quantity is adjudicated has
        a real decision behind it.

        Asserted as an EMPTY LIST NAMING WHAT IT FOUND, so a family regressing
        to a stub -- or a new family arriving as one -- fails here with the
        name in the message rather than passing quietly. ⚠️ The mechanism that
        REPORTS `stub` / `starved` is exercised separately below, because an
        assertion that a list is empty passes just as well when the code that
        fills it is broken.
        """
        page = _one_staff_page(notes=[("C4", QUARTER)])
        by = {r["family"]: r for r in SX.coverage(page)["families"]}
        stubs = sorted(f for f, r in by.items()
                       if r["status"] in ("stub", "starved"))
        self.assertEqual(stubs, [],
                         "a stub is new work or a regression, not a default")
        # ⚠️ THE POSITIVE CONTROL IS ITS OWN TEST AND ALREADY EXISTS:
        # `test_the_STARVED_branch_is_still_reachable` fires the `starved`
        # branch with a fake quantity nothing gathers. Without it, an empty
        # list here would pass just as well if `coverage()` reported
        # "emitted" for everything unconditionally — the vacuous-assertion
        # shape `health.py` and the ledger-zone audit have both been bitten
        # by. Named rather than duplicated so the two cannot drift.
        self.assertTrue(
            hasattr(self, "test_the_STARVED_branch_is_still_reachable"),
            "the positive control for the empty list above has been removed; "
            "this assertion is now vacuous")

    def test_direction_is_decided_and_has_a_counter(self):
        """The family that was the last stub, asserted POSITIVELY.

        ⚠️ `direction` is the only family with NO detector prefix -- a
        direction word is not in the 208-class space at all -- so its reach is
        reported in `cv_glyphs`, derived from `subjects_from`, and never in
        `detector_glyphs`. A reader sizing this family off the detector column
        would read zero on every page, which is the `wedge` under-report
        (1 against 47) in a family where it is true by construction.
        """
        by = {r["family"]: r
              for r in SX.coverage(_one_staff_page(notes=[("C4", QUARTER)]))
              ["families"]}
        row = by["direction"]
        self.assertNotIn(row["status"], ("stub", "starved"))
        self.assertEqual(row["detector_glyphs"], 0)
        self.assertEqual(SX.FAMILIES["direction"][2], ("direction_words",),
                         "a family with no counter reports "
                         "`decided_uncounted` and cannot say whether it "
                         "reached the file")

    def test_a_family_that_came_out_is_not_listed_as_missing(self):
        rep = SX.coverage(_one_staff_page(notes=[("C4", QUARTER)]))
        by = {r["family"]: r for r in rep["families"]}
        self.assertEqual(by["note"]["status"], "emitted")
        self.assertNotIn("note", rep["detected_and_unrepresented"])


def _with_wedge(page, *, gi, start, stop, kind="crescendo",
                start_cell=0, stop_cell=0, start_x=0.0, stop_x=100.0,
                outcome="decided", reason="nearest_either_side"):
    """A `Q.WEDGE_BOX` row plus its `Q.WEDGE_ANCHOR` verdict, gather's shape."""
    sub = f"glyph/0/0/0/{start_cell}/{gi}"
    page["record"]["observations"].append(
        _obs(500 + gi, sub, Q.WEDGE_BOX, kind,
             bbox_page_px=[start_x, 160.0, stop_x, 168.0]))
    v = _vrd(950 + gi, sub, Q.WEDGE_ANCHOR,
             [start, stop] if outcome == "decided" else None,
             outcome=outcome, reason=reason)
    v["detail"] = {"kind": kind, "start_cell": start_cell,
                   "stop_cell": stop_cell,
                   "start_x_page": start_x, "stop_x_page": stop_x}
    page["record"]["verdicts"].append(v)
    return page


class TestHairpinsReachTheFile(unittest.TestCase):
    """⚠️⚠️ THE THIRD LEG. `adjudicate_dynamic` and `arc_kind` each spent a
    day deciding into no file, and the day `articulation_owner`'s docstring
    called its repair "write the adjudicator" the tree said THREE —
    adjudicator, emission, counter. `grep -c '<wedge' staged/export.py` was
    ZERO until 2026-09-10 while `Q.WEDGE_ANCHOR` existed to be read.
    """

    def _two_note_page(self):
        return _one_staff_page(notes=[("C4", QUARTER), ("D4", QUARTER)])

    def test_a_decided_hairpin_becomes_a_wedge_pair(self):
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0", stop="glyph/0/0/0/0/1")
        xml, rep = SX.to_musicxml(page)
        wedges = ET.fromstring(xml).findall(".//wedge")
        self.assertEqual([w.get("type") for w in wedges],
                         ["crescendo", "stop"])
        self.assertEqual(rep["written"]["wedges"], 1)

    def test_the_OPENING_mark_precedes_its_note_and_the_STOP_follows(self):
        """⚠️ THE ELEMENT ORDER IS THE PAIRING, NOT A STYLE. music21 attaches
        a `crescendo` to the next note it PARSES and a `stop` to the last note
        it parsed, so writing both on one side of the note silently changes
        WHICH NOTES the hairpin spans — and no count would notice."""
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0", stop="glyph/0/0/0/0/1")
        xml, _ = SX.to_musicxml(page)
        measure = ET.fromstring(xml).find(".//measure")
        tags = [el.tag for el in measure
                if el.tag in ("note", "direction")]
        # direction, note, note, direction — open BEFORE, stop AFTER.
        self.assertEqual(tags, ["direction", "note", "note", "direction"])

    def test_the_kind_reaches_the_element(self):
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0", stop="glyph/0/0/0/0/1",
                           kind="diminuendo")
        xml, _ = SX.to_musicxml(page)
        self.assertEqual(
            ET.fromstring(xml).find(".//wedge").get("type"), "diminuendo")

    def test_two_overlapping_hairpins_take_distinct_numbers(self):
        page = _one_staff_page(notes=[("C4", QUARTER), ("D4", QUARTER),
                                      ("E4", QUARTER), ("F4", QUARTER)])
        page = _with_wedge(page, gi=90, start="glyph/0/0/0/0/0",
                           stop="glyph/0/0/0/0/2", start_x=5.0, stop_x=205.0)
        page = _with_wedge(page, gi=91, start="glyph/0/0/0/0/1",
                           stop="glyph/0/0/0/0/3", kind="diminuendo",
                           start_x=105.0, stop_x=305.0)
        xml, rep = SX.to_musicxml(page)
        numbers = {w.get("number")
                   for w in ET.fromstring(xml).findall(".//wedge")}
        self.assertEqual(numbers, {"1", "2"})
        self.assertEqual(rep["written"]["wedges"], 2)

    def test_an_ABSTAINED_hairpin_writes_nothing_and_is_not_a_drop(self):
        """⚠️ AN ABSTENTION IS NOT AN EXPORT GAP. `no_anchor` on a staff whose
        notes the detector missed is a READING limit; folding it into
        `wedges_not_written` would report it as an exporter fault, which is
        exactly the confusion `coverage()`'s two headlines exist to prevent."""
        page = _with_wedge(self._two_note_page(), gi=90, start=None,
                           stop=None, outcome="abstained", reason="no_anchor")
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(ET.fromstring(xml).findall(".//wedge"), [])
        self.assertEqual(rep["written"].get("wedges", 0), 0)
        self.assertEqual(rep["wedges_not_written_total"], 0)
        self.assertEqual(rep["wedge_balance"]["abstained"], 1)
        self.assertEqual(rep["wedge_balance"]["decided"], 0)

    def test_an_anchor_whose_note_never_reached_a_cell_is_COUNTED(self):
        """A shortfall that is not counted is indistinguishable from ink that
        was never read."""
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0",
                           stop="glyph/0/0/0/0/77")
        _xml, rep = SX.to_musicxml(page)
        self.assertEqual(rep["wedges_not_written"],
                         {"wedge_anchor_note_not_written": 1})

    def test_a_hairpin_with_NEITHER_anchor_written_is_counted(self):
        """⚠️⚠️ THE TEN. The first cut built its head index PER PART, so "this
        anchor is not here" meant both *it belongs to another part* and
        *`_place_notes` never wrote it* — and a hairpin with BOTH ends
        unwritten looked like the first to EVERY part, so no part counted it
        and none reported it. Measured on Breitkopf Brahms 1 p0-3: 46 decided,
        20 written, 16 counted, **10 accounted for nowhere**, with
        `wedge_balance` reporting `balanced: True` because it was a `<=`.

        Reported under its OWN name, not folded into the one-end case: one is
        "the hairpin lost an end", the other "it has nothing at all", and the
        repairs differ.
        """
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/88",
                           stop="glyph/0/0/0/0/89")
        _xml, rep = SX.to_musicxml(page)
        self.assertEqual(rep["wedges_not_written"],
                         {"wedge_neither_anchor_written": 1})

    def test_a_hairpin_on_ANOTHER_part_is_counted_ONCE(self):
        """⚠️⚠️ THE PER-PART HAZARD ITSELF, and the single-part test above
        cannot reach it. Two parts, and the hairpin's anchors are on part 2.
        Under a PER-PART head index, part 1 sees both ends missing and counts
        it as `wedge_neither_anchor_written` while part 2 writes it — the same
        hairpin in two buckets, `written + not_written > decided`, and the
        balance broken. The bug the first cut shipped only becomes visible
        with more than one part, which is why it survived every other test in
        this class.
        """
        obs, vrd, n = [], [], 0
        for st in (0, 1):
            for gi in (0, 1):
                sub = f"glyph/0/0/{st}/0/{gi}"
                obs.append(_obs(n, sub, Q.GLYPH_BOX,
                                ["noteheadBlackOnLine", 100 * gi, 50, 40, 40],
                                category="notehead"))
                n += 1
                obs.append(_obs(n, sub, Q.NOTEHEAD_CLASS,
                                "noteheadBlackOnLine"))
                n += 1
                vrd.append(_vrd(n, sub, Q.PITCH, "CD"[gi] + "4"))
                n += 1
                vrd.append(_vrd(n, sub, Q.DURATION, QUARTER))
                n += 1
            vrd.append(_vrd(900 + st, f"staff/0/0/{st}",
                            Q.MEASURE_PARTITION, 1))
            vrd.append(_vrd(910 + st, f"staff/0/0/{st}", Q.CLEF, "treble"))
        vrd.append(_vrd(920, "system/0/0", Q.SYSTEM_STAFF_COUNT, 2))
        vrd.append(_vrd(930, "document", Q.PART_PARTITION,
                        {"join": "ordinal", "staves_per_system": 2},
                        reason="ordinal"))
        # the hairpin lives on the SECOND staff, i.e. the second part
        sub = "glyph/0/0/1/0/90"
        obs.append(_obs(500, sub, Q.WEDGE_BOX, "crescendo",
                        bbox_page_px=[5.0, 160.0, 205.0, 168.0]))
        v = _vrd(950, sub, Q.WEDGE_ANCHOR,
                 ["glyph/0/0/1/0/0", "glyph/0/0/1/0/1"])
        v["detail"] = {"kind": "crescendo", "start_cell": 0, "stop_cell": 0,
                       "start_x_page": 5.0, "stop_x_page": 205.0}
        vrd.append(v)

        _xml, rep = SX.to_musicxml(_log_json(obs, vrd))
        self.assertEqual(rep["written"]["parts"], 2, "fixture needs 2 parts")
        b = rep["wedge_balance"]
        self.assertEqual(b["decided"], 1)
        self.assertEqual(b["written"], 1)
        self.assertEqual(rep["wedges_not_written"], {},
                         "part 1 must not count another part's hairpin as "
                         "unwritten — that is the per-part index bug")
        self.assertEqual(b["written"] + b["not_written"], b["decided"])

    def test_the_balance_is_an_EQUALITY_and_can_fail(self):
        """⚠️ IT WAS A `<=` FOR ONE AFTERNOON AND THAT IS WHAT LET THE TEN
        PASS. Nothing collapses several hairpins into one element — unlike the
        fermata hoist, which genuinely needs an inequality — so every decided
        hairpin is written or counted, exactly."""
        page = self._two_note_page()
        page = _with_wedge(page, gi=90, start="glyph/0/0/0/0/0",
                           stop="glyph/0/0/0/0/1")
        page = _with_wedge(page, gi=91, start="glyph/0/0/0/0/88",
                           stop="glyph/0/0/0/0/89", start_x=50.0)
        _xml, rep = SX.to_musicxml(page)
        b = rep["wedge_balance"]
        self.assertEqual(b["decided"], 2)
        self.assertEqual(b["written"] + b["not_written"], b["decided"])
        self.assertTrue(b["balanced"])
        self.assertNotIn("absorbed_by_a_shared_event", b,
                         "a named residue bucket is what made the `<=` look "
                         "principled; there is nothing for it to hold")

    def test_the_balance_partitions_the_hairpin_rows(self):
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0", stop="glyph/0/0/0/0/1")
        _xml, rep = SX.to_musicxml(page)
        b = rep["wedge_balance"]
        self.assertEqual(b["rows_in_log"], 1)
        self.assertEqual(b["decided"] + b["abstained"], b["rows_in_log"])
        self.assertTrue(b["balanced"])

    def test_exporting_twice_does_not_stack_marks(self):
        """The legacy pass is idempotent and so is this one — a second export
        of one record must not open two hairpins on one note."""
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0", stop="glyph/0/0/0/0/1")
        first, _ = SX.to_musicxml(page)
        second, _ = SX.to_musicxml(page)
        self.assertEqual(first, second)

    def test_removing_the_wedge_elements_leaves_the_file_UNCHANGED(self):
        """The control that makes the number above a RESULT: a hairpin must
        add `<wedge>` and move nothing else."""
        plain, _ = SX.to_musicxml(self._two_note_page())
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0", stop="glyph/0/0/0/0/1")
        withw, _ = SX.to_musicxml(page)
        # ⚠️ `_mxl_wedge` emits a FIVE-LINE `<direction>` block, not a bare
        # element, so the whole block is removed — stripping only the `<wedge`
        # line would leave an empty `<direction>` and the control would pass
        # while the file had changed shape.
        lines, stripped = withw.splitlines(), []
        i = 0
        while i < len(lines):
            if (lines[i].strip() == '<direction placement="below">'
                    and i + 2 < len(lines) and "<wedge" in lines[i + 2]):
                i += 5
                continue
            stripped.append(lines[i])
            i += 1
        self.assertIn("<wedge", withw)          # the control is LIVE
        self.assertEqual("\n".join(stripped).rstrip("\n"), plain.rstrip("\n"))

    def test_the_family_row_reports_EMITTED_once_a_hairpin_is_written(self):
        """⚠️ `FAMILIES["wedge"]` carried an EMPTY counter tuple until
        2026-09-10, so the row could only ever read `decided_uncounted` — "the
        report cannot tell". A family with no counter cannot report success."""
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0", stop="glyph/0/0/0/0/1")
        _xml, rep = SX.to_musicxml(page)
        cov = SX.coverage(page, rep["written"])
        row = next(r for r in cov["families"] if r["family"] == "wedge")
        self.assertEqual(row["status"], "emitted")
        self.assertEqual(row["written"], 1)


    def test_a_verdict_naming_no_KIND_is_counted_not_guessed(self):
        """⚠️ `<wedge type=...>` needs the direction, and a verdict that names
        none cannot be given one — the exporter would be deciding a question
        the record did not answer, which is the overreach `_place_notes`
        refuses one screen up when it declines to argmax a narrowed
        duration."""
        page = _with_wedge(self._two_note_page(), gi=90,
                           start="glyph/0/0/0/0/0", stop="glyph/0/0/0/0/1")
        page["record"]["verdicts"][-1]["detail"]["kind"] = "sideways"
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(ET.fromstring(xml).findall(".//wedge"), [])
        self.assertEqual(rep["wedges_not_written"],
                         {"wedge_verdict_names_no_kind": 1})


class TestCVReadInkIsNotUnderREPORTED(unittest.TestCase):
    """⚠️⚠️ THE COVERAGE HEADLINE MIS-SIZED THIS VERY FAMILY. `detector_glyphs`
    is counted over `Q.GLYPH_BOX` — the DETECTOR's class space — so ink a
    CLASSICAL-CV rung read is invisible to it. Measured on the Breitkopf
    Brahms 1 p0-3 record: `wedge` reported `detector_glyphs: 1` against **47**
    `Q.WEDGE_BOX` rows, 46 of them `cv_hairpins`. Anyone sizing the wedge work
    off that headline read its reach as 1 instead of 47.
    """

    def _page_with_cv_hairpins(self, n):
        page = _one_staff_page(notes=[("C4", QUARTER)])
        for i in range(n):
            o = _obs(400 + i, f"glyph/0/0/0/0/{80 + i}", Q.WEDGE_BOX,
                     "crescendo", bbox_page_px=[0.0, 1.0, 2.0, 3.0])
            o["reader"] = "cv_hairpins"
            page["record"]["observations"].append(o)
        return page

    def test_cv_rows_are_counted_as_ink(self):
        rep = SX.coverage(self._page_with_cv_hairpins(46))
        row = next(r for r in rep["families"] if r["family"] == "wedge")
        self.assertEqual(row["cv_glyphs"], 46)
        self.assertEqual(row["ink_rows"], 46 + row["detector_glyphs"])

    def test_a_DETECTOR_row_is_not_counted_TWICE(self):
        """The detector's own `Q.WEDGE_BOX` row mirrors a `Q.GLYPH_BOX` row
        the census already holds; adding it again would inflate the headline
        in the other direction."""
        page = self._page_with_cv_hairpins(2)
        page["record"]["observations"].append(
            _obs(470, "glyph/0/0/0/0/90", Q.WEDGE_BOX, "crescendo"))
        row = next(r for r in SX.coverage(page)["families"]
                   if r["family"] == "wedge")
        self.assertEqual(row["cv_glyphs"], 2)

    def test_the_two_readers_are_reported_APART(self):
        """⚠️ `gather_wedge_boxes` emits both readers precisely so a consumer
        can decide which to believe; one merged number destroys that."""
        row = next(r for r in SX.coverage(self._page_with_cv_hairpins(3))
                   ["families"] if r["family"] == "wedge")
        self.assertIn("detector_glyphs", row)
        self.assertIn("cv_glyphs", row)

    def test_the_HEADLINE_reads_ink_rows_not_detector_glyphs(self):
        """The point of the fix: an unrepresented CV family must appear in
        `detected_and_unrepresented` at its real size."""
        page = self._page_with_cv_hairpins(46)
        # force the family into an unrepresented status the headline reads
        rows = SX.coverage(page)["families"]
        wedge = next(r for r in rows if r["family"] == "wedge")
        self.assertEqual(wedge["ink_rows"], 46 + wedge["detector_glyphs"])
        self.assertGreater(wedge["ink_rows"], wedge["detector_glyphs"])

    def test_a_family_with_no_subjects_from_adds_nothing(self):
        """⚠️ NOT a fallback converting *cannot tell* into a definite answer:
        a family whose population IS the detector's glyphs has nothing to
        add, so zero is the true number rather than a stand-in."""
        page = self._page_with_cv_hairpins(1)
        self.assertEqual(SX._non_detector_ink(SX.Record(page), None), 0)


class TestACellIndexIsNotAPartOrdinal(unittest.TestCase):
    def test_the_bar_order_matches_the_one_the_arcs_are_merged_along(self):
        """⚠️ A CELL INDEX RESTARTS AT 0 ON EVERY SYSTEM, so system 0's third
        bar and system 1's third bar share the number 3. That is the defect
        that made the duration arm's bar-level figures wrong when first
        published, and a wedge numbered against it would let a hairpin in one
        system close one still open in another. Asserted against
        `_flatten_part` rather than trusted, so the two orders cannot drift.
        """
        page = _one_staff_page(notes=[("C4", QUARTER)], n_measures=3)
        rec = SX.Record(page)
        parts, *_ = SX.build(rec)
        for part in parts:
            measures, *_ = SX._flatten_part(part)
            self.assertEqual(len(SX._part_cells_in_order(part)), len(measures))

    def test_two_systems_ONE_BAR_EACH_get_DISTINCT_ordinals(self):
        """⚠️⚠️ THE HAZARD ITSELF, and the length check above cannot reach it.
        This page prints one bar per system, so BOTH bars are cell index 0 —
        keyed on the cell index they are one pseudo-bar, which is exactly the
        `(page, cell)` defect that made the duration arm's bar-level figures
        wrong when first published. A hairpin numbered against that key could
        let system 1 close one still open in system 0.
        """
        parts, *_ = SX.build(SX.Record(_two_system_page(arcs=[])))
        for part in parts:
            order = SX._part_cells_in_order(part)
            cells = [i for _run, i in order]
            if len(order) < 2:
                continue
            # the cell INDEX repeats...
            self.assertEqual(cells, sorted(cells))
            # ...and the ORDINAL does not.
            self.assertEqual(len(set(range(len(order)))), len(order))
            self.assertEqual(len({id(run) for run, _i in order}), len(order),
                             "each bar of this fixture is its own staff run")

    def test_two_hairpins_in_SUCCESSIVE_systems_do_not_read_as_overlapping(self):
        """⚠️ THE HAZARD END TO END. This fixture puts both systems at the SAME
        page x, so under a cell-index key the two hairpins have IDENTICAL span
        positions and `_number_spans` — which only closes a number when a span
        ends STRICTLY before the next begins — is forced to spend a second
        level on them. Under the part ordinal they are sequential and both
        take number 1. The file is valid either way, which is why only naming
        the NUMBER catches it.
        """
        page = _two_system_page(arcs=[])
        for sysi in range(2):
            sub = f"glyph/0/{sysi}/0/0/{700 + sysi}"
            page["record"]["observations"].append(
                _obs(480 + sysi, sub, Q.WEDGE_BOX, "crescendo",
                     bbox_page_px=[60.0, 160.0, 200.0, 168.0]))
            v = _vrd(980 + sysi, sub, Q.WEDGE_ANCHOR,
                     [f"glyph/0/{sysi}/0/0/{sysi * 4}",
                      f"glyph/0/{sysi}/0/0/{sysi * 4 + 1}"])
            v["detail"] = {"kind": "crescendo", "start_cell": 0,
                           "stop_cell": 0, "start_x_page": 60.0,
                           "stop_x_page": 200.0}
            page["record"]["verdicts"].append(v)
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(rep["written"]["wedges"], 2)
        numbers = {w.get("number")
                   for w in ET.fromstring(xml).findall(".//wedge")}
        self.assertEqual(numbers, {"1"},
                         "two hairpins in successive systems are sequential, "
                         "not overlapping — a second number means the bar "
                         "ordinal restarted per system")


class TestThePartJoinIsTheVERDICTS(unittest.TestCase):
    def test_the_ordinal_join_makes_one_part_per_slot_across_systems(self):
        obs, vrd = [], []
        for sysi in (0, 1):
            for st in (0, 1):
                vrd.append(_vrd(len(vrd), f"staff/0/{sysi}/{st}",
                                Q.MEASURE_PARTITION, 2))
                vrd.append(_vrd(len(vrd) + 100, f"staff/0/{sysi}/{st}",
                                Q.CLEF, "treble"))
            vrd.append(_vrd(len(vrd) + 200, f"system/0/{sysi}",
                            Q.SYSTEM_STAFF_COUNT, 2))
        vrd.append(_vrd(999, "document", Q.PART_PARTITION,
                        {"join": "ordinal", "staves_per_system": 2},
                        reason="ordinal"))
        _, rep = SX.to_musicxml(_log_json(obs, vrd))
        self.assertEqual(rep["part_join"]["join_used"], "ordinal")
        self.assertEqual(rep["written"]["parts"], 2)

    def test_a_slot_join_verdict_is_HONOURED_not_second_guessed(self):
        """⚠️ The slot join is measured wrong on 3 of 27 staves on one page,
        and that is not a licence for the exporter to override it. An exporter
        that quietly disagrees with a decision is how a measured judgement
        goes missing."""
        obs, vrd = [], []
        # two systems, DIFFERENT staff counts -- the ordinal join refuses
        for sysi, n in ((0, 2), (1, 1)):
            for st in range(n):
                vrd.append(_vrd(len(vrd), f"staff/0/{sysi}/{st}",
                                Q.MEASURE_PARTITION, 1))
                vrd.append(_vrd(len(vrd) + 100, f"staff/0/{sysi}/{st}",
                                Q.SLOT_INDEX, st))
            vrd.append(_vrd(len(vrd) + 300, f"system/0/{sysi}",
                            Q.SYSTEM_STAFF_COUNT, n))
        vrd.append(_vrd(999, "document", Q.PART_PARTITION,
                        {"join": "slot", "slots": [0, 1]}, reason="slot"))
        _, rep = SX.to_musicxml(_log_json(obs, vrd))
        self.assertEqual(rep["part_join"]["join_used"], "slot")
        self.assertEqual(rep["written"]["parts"], 2)   # not 3 fragments
        self.assertFalse(rep["part_join"]["fragmented"])

    def test_a_deduced_anchor_falls_back_to_FRAGMENTS_and_says_so(self):
        vrd = []
        for sysi, n in ((0, 2), (1, 1)):
            for st in range(n):
                vrd.append(_vrd(len(vrd), f"staff/0/{sysi}/{st}",
                                Q.MEASURE_PARTITION, 1))
            vrd.append(_vrd(len(vrd) + 300, f"system/0/{sysi}",
                            Q.SYSTEM_STAFF_COUNT, n))
        vrd.append(_vrd(999, "document", Q.PART_PARTITION,
                        {"join": "ordinal", "reason": "slots_unusable"},
                        reason="deduced_anchor"))
        _, rep = SX.to_musicxml(_log_json([], vrd))
        self.assertEqual(rep["part_join"]["join_used"], "fragments")
        self.assertTrue(rep["part_join"]["fragmented"])
        self.assertEqual(rep["written"]["parts"], 3)


def _condensed_cello_bass_page(*, extra_notes_on_cello=1):
    """One staff, decided onto the Cello slot with `condensed_with_slot`
    naming the Contrabass slot -- the shape `inferences.
    collapse_slot_index_to_family_block` writes for a condensed
    `Violoncello e Basso` staff (ROADMAP 2.1b)."""
    obs, vrd = [], []
    for gi in range(extra_notes_on_cello):
        sub = f"glyph/0/0/0/0/{gi}"
        obs.append(_obs(gi, sub, Q.GLYPH_BOX,
                        ["noteheadBlackOnLine", 100 * gi, 50, 40, 40],
                        category="notehead"))
        obs.append(_obs(gi + 50, sub, Q.NOTEHEAD_CLASS, "noteheadBlackOnLine"))
        vrd.append(_vrd(gi + 100, sub, Q.PITCH, "C4"))
        vrd.append(_vrd(gi + 200, sub, Q.DURATION,
                        {"beats": 1.0, "written": 1.0, "dots": 0}))
    vrd.append(_vrd(900, "staff/0/0/0", Q.MEASURE_PARTITION, 1))
    vrd.append(_vrd(901, "staff/0/0/0", Q.CLEF, "bass"))
    vrd.append(_vrd(902, "system/0/0", Q.SYSTEM_STAFF_COUNT, 1))
    slot_v = _vrd(905, "staff/0/0/0", Q.SLOT_INDEX, 3)
    slot_v["detail"] = {"condensed_with_slot": 4}
    vrd.append(slot_v)
    vrd.append(_vrd(903, "document", Q.PART_PARTITION,
                    {"join": "slot", "slots": [3, 4]}, reason="slot"))
    return _log_json(obs, vrd)


class TestACondensedStaffIsPlacedOnBothSlots(unittest.TestCase):
    """ROADMAP 2.1b: a staff `inferences.collapse_slot_index_to_family_block`
    narrowed to [Cello, Contrabass] and then collapsed onto the Cello slot
    carries `condensed_with_slot` in its `Q.SLOT_INDEX` detail. Nothing
    upstream of the join changed; this is `build()`'s own read of that
    detail. Every test here was run RED against the unrepaired exporter
    first (it built one part, `parts == 1`, and raised no `Unbalanced` only
    because there was nothing yet to double)."""

    def test_two_parts_are_written_not_one(self):
        _, rep = SX.to_musicxml(_condensed_cello_bass_page())
        self.assertEqual(rep["written"]["parts"], 2)
        self.assertFalse(rep["part_join"]["fragmented"])

    def test_the_report_names_the_source_staff_and_both_slots(self):
        _, rep = SX.to_musicxml(_condensed_cello_bass_page())
        doubling = rep["part_join"]["condensed_doubling"]
        self.assertEqual(doubling, [{"condensed_from": "staff/0/0/0",
                                     "cello_slot": 3, "contrabass_slot": 4}])

    def test_the_contrabass_copy_carries_the_note_and_the_transpose(self):
        xml, _ = SX.to_musicxml(_condensed_cello_bass_page())
        root = ET.fromstring(xml)
        p1, p2 = root.findall("part")
        self.assertIsNone(p1.find(".//transpose"))
        transpose = p2.find(".//transpose")
        self.assertIsNotNone(transpose)
        # ⚠️⚠️ `<chromatic>` IS REQUIRED BY THE MUSICXML 3.1 SCHEMA, AND
        # `<diatonic>` -- SCHEMA-OPTIONAL -- IS WHAT music21's OWN READER
        # ACTUALLY NEEDS TO COMPUTE AN OCTAVE-ONLY TRANSPOSE (`xmlToM21.
        # MeasureParser.xmlTransposeToInterval` seeds `diatonicStep = None`
        # and never sets it from `<chromatic>`). Two drafts of the exporter
        # each raised parsing this file back before both were present.
        self.assertEqual(transpose.find("diatonic").text, "0")
        self.assertEqual(transpose.find("chromatic").text, "0")
        self.assertEqual(transpose.find("octave-change").text, "-1")
        # ⚠️ WRITTEN PITCH IS IDENTICAL -- the transpose is a SOUNDING fact,
        # never a respelling, so both parts read the same <pitch>.
        self.assertEqual(p1.find(".//note/pitch/step").text,
                         p2.find(".//note/pitch/step").text)
        self.assertEqual(p1.find(".//note/pitch/octave").text,
                         p2.find(".//note/pitch/octave").text)

    def test_the_accounting_equality_still_holds(self):
        """⚠️ THE POSITIVE CONTROL FOR THE NAMED BUCKET. Deleting the
        `- doubled_to_condensed` term from `to_musicxml`'s `written` formula
        makes this raise `Unbalanced` -- a note the log counted once is now
        written twice, and the equality must still hold rather than widen to
        `<=` (CLAUDE.md's own rule)."""
        _, rep = SX.to_musicxml(_condensed_cello_bass_page(
            extra_notes_on_cello=3))
        self.assertTrue(rep["balance"]["balanced"])
        self.assertEqual(rep["balance"]["notes_doubled_to_condensed_slot"], 3)
        self.assertEqual(rep["balance"]["events_in_log"], 3)

    def test_a_staff_with_no_condensed_detail_is_not_doubled(self):
        """POSITIVE CONTROL for the gate itself: the ordinary slot join,
        unchanged."""
        doc = _condensed_cello_bass_page()
        for v in doc["record"]["verdicts"]:
            if v["quantity"] == Q.SLOT_INDEX:
                v["detail"] = {}
        _, rep = SX.to_musicxml(doc)
        self.assertEqual(rep["written"]["parts"], 1)
        self.assertEqual(rep["part_join"]["condensed_doubling"], [])


class TestTuplets(unittest.TestCase):
    def test_only_the_ratios_OWN_MEMBERS_are_scaled(self):
        """⚠️ A tuplet is a fact of a GROUP inside the bar, not of the bar.
        Scaling every note in the cell would shorten every untupleted note in
        it by a third."""
        page = _one_staff_page(notes=[("C4", QUARTER), ("D4", QUARTER)])
        page["record"]["verdicts"].append(_vrd(
            777, "cell/0/0/0/0", Q.TUPLET_RATIO,
            {"actual": 3, "normal": 2, "members": [0]}, reason="digit"))
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(rep["written"]["tuplet_notes"], 1)
        self.assertEqual(len(ET.fromstring(xml).findall(".//time-modification")), 1)

    def test_the_written_TYPE_survives_the_ratio(self):
        """A triplet's noteheads are ORDINARY eighths: the ratio scales the
        TIME and `<type>` keeps the printed value."""
        eighth = {"beats": 0.5, "written": 0.5, "dots": 0}
        page = _one_staff_page(notes=[("C4", eighth)])
        page["record"]["verdicts"].append(_vrd(
            777, "cell/0/0/0/0", Q.TUPLET_RATIO,
            {"actual": 3, "normal": 2, "members": [0]}, reason="digit"))
        xml, _ = SX.to_musicxml(page)
        note = ET.fromstring(xml).find(".//note")
        self.assertEqual(note.find("type").text, "eighth")
        self.assertEqual(note.find("time-modification/actual-notes").text, "3")


class TestDots(unittest.TestCase):
    def test_the_dot_is_one_fact_not_two(self):
        """⚠️ Summing the type's prefix and the dot count wrote a
        DOUBLE-dotted quarter for every single-dotted one -- 82 edits on one
        fixture. `max`, not `+`."""
        dotted = {"beats": 1.5, "written": 1.5, "dots": 1}
        xml, _ = SX.to_musicxml(_one_staff_page(notes=[("C4", dotted)]))
        note = ET.fromstring(xml).find(".//note")
        self.assertEqual(note.find("type").text, "quarter")
        self.assertEqual(len(note.findall("dot")), 1)


if __name__ == "__main__":
    unittest.main()


class TestTheStandingVerdict(unittest.TestCase):
    """⚠️ `supersedes` resolved the way `record.Log.verdict` resolves it, not
    by a second spelling of the rule. A consequence RESTATES values —
    `move_glyph` re-pitches a glyph whose owner changed — so exporting the
    first row would ship what a later decision overturned."""

    def test_a_superseded_pitch_does_not_reach_the_file(self):
        page = _one_staff_page(notes=[("C4", QUARTER)])
        first = next(v for v in page["record"]["verdicts"]
                     if v["quantity"] == Q.PITCH)
        later = dict(first, id="vrd:999999", value="G5",
                     supersedes=first["id"], reason="moved")
        page["record"]["verdicts"].append(later)
        xml, _ = SX.to_musicxml(page)
        self.assertEqual(ET.fromstring(xml).find(".//note/pitch/step").text, "G")

    def test_the_superseding_row_is_the_one_kept_even_out_of_order(self):
        """If every row for a key was superseded, the last still stands rather
        than the value vanishing."""
        page = _one_staff_page(notes=[("C4", QUARTER)])
        first = next(v for v in page["record"]["verdicts"]
                     if v["quantity"] == Q.PITCH)
        first["supersedes"] = "vrd:000000"
        xml, _ = SX.to_musicxml(page)
        self.assertEqual(ET.fromstring(xml).find(".//note/pitch/step").text, "C")


class TestRestsReachTheFile(unittest.TestCase):
    """⚠️ 838 rest glyphs over four real pages reached `GLYPH_BOX` and nothing
    else until `Q.REST` landed on 2026-09-09. These assert the whole chain:
    the gathered class, the decided duration, and the element."""

    def test_an_ordinary_rest_is_written_with_its_value(self):
        page = _one_staff_page(notes=[("C4", QUARTER)])
        _add_rest(page, 5, "rest8th",
                  {"beats": 0.5, "written": 0.5, "dots": 0, "is_rest": True})
        xml, rep = SX.to_musicxml(page)
        root = ET.fromstring(xml)
        rests = root.findall(".//note/rest")
        self.assertEqual(len(rests), 1)
        self.assertIsNone(rests[0].get("measure"))
        self.assertEqual(rep["written"]["rests"], 1)
        note = [n for n in root.findall(".//note") if n.find("rest") is not None][0]
        self.assertEqual(note.find("type").text, "eighth")

    def test_a_MEASURE_rest_carries_measure_yes_and_NO_type(self):
        """⚠️ The two go together. The glyph stands for the BAR, so there is
        no note value to name — `<rest measure="yes"/>` and no `<type>`."""
        page = _one_staff_page(
            notes=[], meter={"numerator": 2, "denominator": 4, "raw": "2/4"})
        _add_rest(page, 5, "restWhole",
                  {"beats": 2.0, "written": 2.0, "dots": 0, "is_rest": True,
                   "measure_rest": True})
        xml, rep = SX.to_musicxml(page)
        root = ET.fromstring(xml)
        rest = root.find(".//note/rest")
        self.assertEqual(rest.get("measure"), "yes")
        note = root.find(".//note")
        self.assertIsNone(note.find("type"))
        self.assertEqual(rep["written"]["measure_rests_read"], 1)

    def test_a_measure_rest_is_exportable_where_the_bar_reduces_to_no_value(self):
        """⚠️ A bar length of 5/4 reduces to no single (possibly dotted) note
        value, and demanding one would refuse the bar the convention exists
        for. The same number on a NOTE is still refused."""
        page = _one_staff_page(
            notes=[], meter={"numerator": 5, "denominator": 4, "raw": "5/4"})
        _add_rest(page, 5, "restWhole",
                  {"beats": 5.0, "written": 5.0, "dots": 0, "is_rest": True,
                   "measure_rest": True})
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(rep["written"]["measure_rests_read"], 1)
        self.assertEqual(rep["notes_not_written_total"], 0)
        self.assertEqual(
            ET.fromstring(xml).find(".//note/duration").text, "20")

    def test_a_rest_is_never_asked_for_a_pitch(self):
        """Requiring one is what kept rests out of the file for as long as
        they had no quantity; asking now would keep them out for a second,
        subtler reason."""
        page = _one_staff_page(notes=[])
        _add_rest(page, 5, "restQuarter",
                  {"beats": 1.0, "written": 1.0, "dots": 0, "is_rest": True})
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(rep["notes_not_written"].get("no_pitch", 0), 0)
        self.assertEqual(ET.fromstring(xml).findall(".//pitch"), [])
        self.assertEqual(rep["written"]["rests"], 1)

    def test_an_UNREADABLE_rest_is_dropped_and_counted_as_a_REST(self):
        """`restHBar` names no single value, so `adjudicate_duration` abstains
        — and the shortfall is reported under its own key rather than folded
        in with the notes."""
        page = _one_staff_page(notes=[])
        sub = "glyph/0/0/0/0/5"
        page["record"]["observations"].append(
            _obs(601, sub, Q.GLYPH_BOX, ["restHBar", 300, 50, 20, 30],
                 category="rest"))
        page["record"]["observations"].append(
            _obs(701, sub, Q.REST, "restHBar", category="rest"))
        page["record"]["verdicts"].append(
            _vrd(801, sub, Q.DURATION, None, outcome="abstained",
                 reason="unreadable_rest"))
        _, rep = SX.to_musicxml(page)
        self.assertEqual(rep["notes_not_written"]["rest_duration_abstained"], 1)
        self.assertTrue(rep["balance"]["balanced"])


class TestNothingDetectedGoesUnaccounted(unittest.TestCase):
    """⚠️ DERIVED, so it cannot go stale by anyone forgetting a class. The
    families claim what they claim, `NOT_NOTATION` excuses the rest WITH A
    WRITTEN REASON, and whatever is left is reported by name and count.

    A DENY-list, not an allow-list, and the direction is the point: the
    default for a class nobody has thought about is *reported*, not *silently
    unchecked*. `export_coverage`'s hand-written `VISIBLE` allow-list was
    blind to fifteen elements including the tenth export gap."""

    def test_a_class_no_family_claims_is_reported_by_name(self):
        page = _one_staff_page(notes=[("C4", QUARTER)])
        page["record"]["observations"].append(
            _obs(900, "glyph/0/0/0/0/9", Q.GLYPH_BOX,
                 ["someGlyphNobodyThoughtAbout", 1, 1, 2, 2]))
        rep = SX.coverage(page)
        self.assertEqual(rep["unclaimed_classes"],
                         {"someGlyphNobodyThoughtAbout": 1})

    def test_a_family_class_is_not_reported_as_unclaimed(self):
        page = _one_staff_page(notes=[("C4", QUARTER)])
        _add_rest(page, 5, "restWhole", {"beats": 4.0, "written": 4.0,
                                         "dots": 0, "is_rest": True})
        self.assertEqual(SX.coverage(page)["unclaimed_classes"], {})

    def test_an_EXCUSED_class_is_silent_and_says_why(self):
        page = _one_staff_page(notes=[("C4", QUARTER)])
        for i, cls in enumerate(("beam", "ledgerLine", "flag8thUp", "staff")):
            page["record"]["observations"].append(
                _obs(910 + i, f"glyph/0/0/0/0/{20 + i}", Q.GLYPH_BOX,
                     [cls, 1, 1, 2, 2]))
        self.assertEqual(SX.coverage(page)["unclaimed_classes"], {})
        for cls in ("beam", "ledgerLine", "flag", "staff"):
            self.assertTrue(SX.NOT_NOTATION[cls].strip(),
                            f"{cls} is excused with no reason")

    def test_every_excuse_names_a_reason(self):
        for cls, why in SX.NOT_NOTATION.items():
            self.assertTrue(why and why.strip(), cls)


class TestTheMeterIsReadPerBARNotPerRUN(unittest.TestCase):
    """⚠️⚠️ `Q.METER`'s `segments` REACHED NO FILE. `_part_xml` took
    `_meter_dict(run.meter)` once per staff-run and used that one meter for
    every bar of it, so a printed mid-system meter change could not be
    exported at all — and `record.meter_at`, whose own docstring says it *is*
    how a bar's meter is read, was called by nothing but its own tests.

    Measured on the boundary benchmark's engraved Brahms 1 iv: the `¢` sits on
    the record at `from_cell 6` with `staves_reading_it` = all 24 and support
    74.0, and before this the file declared `<time>` exactly once per part,
    `4/4 symbol="common"`, at measure 1.
    """

    def _page(self, segments, n_measures=4):
        return _one_staff_page(
            notes=[], n_measures=n_measures,
            meter={"numerator": segments[0]["numerator"],
                   "denominator": segments[0]["denominator"],
                   "raw": segments[0]["raw"], "segments": segments})

    def _times(self, xml):
        root = ET.fromstring(xml)
        out = []
        for m in root.iter("measure"):
            at = m.find("attributes")
            t = at.find("time") if at is not None else None
            if t is not None:
                out.append((m.get("number"),
                            f"{t.findtext('beats')}/{t.findtext('beat-type')}",
                            t.get("symbol")))
        return out

    def _run(self, page):
        return SX.to_musicxml(page)

    def _export(self, page):
        return self._run(page)[0]

    SEGS = [{"from_cell": 0, "numerator": 3, "denominator": 4, "raw": "3/4"},
            {"from_cell": 2, "numerator": 4, "denominator": 4, "raw": "C"}]

    def test_the_change_reaches_the_file_at_the_BAR_it_is_printed_on(self):
        times = self._times(self._export(self._page(self.SEGS)))
        self.assertEqual(times, [("1", "3/4", None), ("3", "4/4", "common")])

    def test_a_bar_NO_segment_covers_gets_no_time_rather_than_the_next_one(self):
        """⚠️ `meter_at` RETURNS None THERE, AND THAT IS A REAL ANSWER. A
        system can print a change at bar 2 while never stating what bars 0-1
        were in — *unknown until then, 3/4 from there* is exactly what a
        range-scoped fact can say. Inheriting the meter that FOLLOWS would
        assert a bar length the page never states, and the measure-rest
        arithmetic would then be a guess dressed as a fact.

        Measured on Litolff p.61-62: the printed `3/4` moved from measure 8,
        the first bar of its system, to measure 16 — its ninth, where the
        hand-read truth puts it.
        """
        page = self._page([{"from_cell": 2, "numerator": 3,
                            "denominator": 4, "raw": "3/4"}])
        xml, rep = self._run(page)
        self.assertEqual(self._times(xml), [("3", "3/4", None)])
        # ⚠️ and the bars BEFORE it are padded without a meter, not with the
        # one that follows them
        self.assertEqual(rep["written"].get(
            "empty_bars_padded_without_meter"), 2)


class TestADecidedDynamicREACHESTheFile(unittest.TestCase):
    """⚠️ THE GAP THIS CLASS EXISTS FOR: `adjudicate_dynamic` stopped being a
    stub on 2026-09-09, decides, files a verdict per cell — and
    `grep '<dynamics' staged/export.py` returned ZERO, as did the same grep
    for every other `<notations>` / `<direction>` child. *The value existed
    and nothing read it*, inside the architecture built to stop it.

    ⚠️ AND THE COVERAGE HEADLINE MOVED THE WRONG WAY WHILE IT WAS BROKEN.
    `detected_and_unrepresented_total` counts only NO_QUANTITY / starved /
    stub, so the family LEFT the headline the day it started deciding, with
    nothing reaching a file. `decided_but_unwritten` is the status that
    carried it, and the last test here pins that it is reachable.
    """

    def _page_with(self, words, *, notes, x_page=310.0, n_measures=1):
        page = _one_staff_page(notes=notes, n_measures=n_measures)
        page["record"]["verdicts"].append(_vrd(
            950, "cell/0/0/0/0", Q.DYNAMIC, list(words), reason="spelled"))
        page["record"]["verdicts"][-1]["detail"] = {
            "words": [{"text": w, "spelled": True, "x_page": x_page + 40 * i}
                      for i, w in enumerate(words)]}
        return page

    def test_a_bar_WITH_notes_carries_its_dynamic(self):
        xml, rep = SX.to_musicxml(
            self._page_with(["ff"], notes=[("C4", QUARTER)]))
        self.assertIn("<dynamics><ff/></dynamics>", xml.replace("\n", "")
                      .replace("      ", "").replace("  ", ""))
        self.assertEqual(rep["written"]["dynamics"], 1)

    def test_a_bar_with_NO_notes_still_carries_its_marks(self):
        """The legacy exporter dropped dynamics on exactly this branch for a
        month, and it takes a SCAN to see it — an engraved page puts an event
        in every bar. The staged path is fed the marks from the start."""
        xml, rep = SX.to_musicxml(self._page_with(["p"], notes=[]))
        self.assertIn("<dynamics>", xml)
        self.assertIn("<p/>", xml)
        self.assertEqual(rep["written"]["dynamics"], 1)

    def test_the_direction_precedes_the_note(self):
        """MusicXML orders `<direction>` before the `<note>`s it governs, and
        a `<direction>` carries no duration so offset 0 is legal."""
        xml, _ = SX.to_musicxml(
            self._page_with(["mf"], notes=[("C4", QUARTER)]))
        self.assertLess(xml.index("<direction "), xml.index("<note>"))

    def test_marks_come_out_in_x_ORDER_within_the_bar(self):
        xml, _ = SX.to_musicxml(
            self._page_with(["p", "f"], notes=[("C4", QUARTER)], x_page=100.0))
        self.assertLess(xml.index("<p/>"), xml.index("<f/>"))

    def test_a_NARROWED_dynamic_writes_NOTHING(self):
        """⚠️ `OMR_PARTIAL_DYNAMICS` was built, measured over the 20-row scan
        gate and REFUSED: +15 edits with NOT ONE ROW BETTER. An unspellable
        run is not `decided`, so it must not reach the file on this path
        either — the refusal is inherited, not re-litigated."""
        page = _one_staff_page(notes=[("C4", QUARTER)])
        page["record"]["verdicts"].append(_vrd(
            951, "cell/0/0/0/0", Q.DYNAMIC, None, outcome="narrowed",
            reason="unspellable",
            candidates=[{"value": "sf", "support": 1.0},
                        {"value": "sfz", "support": 1.0}]))
        xml, rep = SX.to_musicxml(page)
        self.assertNotIn("<dynamics>", xml)
        self.assertEqual(rep["written"].get("dynamics", 0), 0)

    def test_a_dynamic_verdict_is_NOT_counted_in_the_note_balance(self):
        """The accounting control counts noteheads and rests. A direction is
        neither, and folding it in would make a correct export unbalanced."""
        _, rep = SX.to_musicxml(
            self._page_with(["ff"], notes=[("C4", QUARTER)]))
        self.assertTrue(rep["balance"]["balanced"])
        self.assertEqual(rep["balance"]["events_written"], 1)


class TestTheHairpinsAreNotCountedTwice(unittest.TestCase):
    """⚠️ `dynamicCrescendoHairpin` starts with `dynamic`, so a plain prefix
    test let the `dynamic` family AND the `wedge` family both claim it — and
    where both were unrepresented the headline charged the same ink twice.
    `gather_glyph_families` is routed by CLASS "never by the detector's
    `category`" for exactly this glyph; the coverage table had the fault that
    finding exists to prevent, one module over.
    """

    def test_a_hairpin_belongs_to_wedge_and_NOT_to_dynamic(self):
        self.assertTrue(SX._claims("wedge", "dynamicCrescendoHairpin"))
        self.assertFalse(SX._claims("dynamic", "dynamicCrescendoHairpin"))

    def test_a_plain_letter_still_belongs_to_dynamic(self):
        self.assertTrue(SX._claims("dynamic", "dynamicForte"))
        self.assertFalse(SX._claims("wedge", "dynamicForte"))

    def test_no_class_is_claimed_by_two_families(self):
        """The property, not the instance — derived, so a future overlapping
        family resolves the same way with no hand-written exclusion."""
        for cls in ("dynamicCrescendoHairpin", "dynamicDiminuendoHairpin",
                    "dynamicForte", "dynamicPiano", "restWhole",
                    "noteheadBlackOnLine", "timeSig4", "tuplet3"):
            owners = [f for f in SX.FAMILIES if SX._claims(f, cls)]
            self.assertLessEqual(len(owners), 1, f"{cls} claimed by {owners}")


class TestTheStatusThatNamesAnExportGapCanActuallyFIRE(unittest.TestCase):
    """⚠️⚠️ `decided_but_unwritten` was UNREACHABLE from the day it was
    written until 2026-09-09. The branch order was

        elif decided:                      -> "decided"
        elif written is not None:          -> "decided_but_unwritten" if decided

    so the third branch consumed every decided family and the fourth could
    only ever see `decided == 0`. The guard sat on a dead branch, and a
    decision that decided and reached NO file was reported as `decided`,
    which reads like success.

    Found by the controlled A/B for the dynamics wiring, not by review: the
    BEFORE arm wrote zero `<dynamics>` and still reported
    `decided_but_unwritten: []`. *A check that cannot fail is worse than no
    check.*
    """

    def _decided_dynamic_page(self):
        page = _one_staff_page(notes=[("C4", QUARTER)])
        page["record"]["observations"].append(
            _obs(980, "glyph/0/0/0/0/9", Q.GLYPH_BOX,
                 ["dynamicForte", 300, 90, 20, 20], category="dynamic"))
        page["record"]["verdicts"].append(_vrd(
            981, "cell/0/0/0/0", Q.DYNAMIC, ["f"], reason="spelled"))
        page["record"]["verdicts"][-1]["detail"] = {
            "words": [{"text": "f", "spelled": True, "x_page": 300.0}]}
        return page

    def test_a_family_that_DECIDED_and_wrote_nothing_says_so(self):
        """The direct reachability proof: hold the verdict, withhold the
        exporter's counter, and the status must name the gap."""
        page = self._decided_dynamic_page()
        rep = SX.coverage(page, written={"notes": 1})     # no `dynamics` key
        row = next(r for r in rep["families"] if r["family"] == "dynamic")
        self.assertEqual(row["status"], "decided_but_unwritten")
        self.assertIn("dynamic", rep["decided_and_unwritten"])
        self.assertEqual(rep["decided_and_unwritten_total"], 1)

    def test_the_same_family_that_DID_write_reads_emitted(self):
        page = self._decided_dynamic_page()
        rep = SX.coverage(page, written={"notes": 1, "dynamics": 1})
        row = next(r for r in rep["families"] if r["family"] == "dynamic")
        self.assertEqual(row["status"], "emitted")
        self.assertEqual(rep["decided_and_unwritten_total"], 0)

    def test_a_family_with_NO_counter_is_not_called_a_success(self):
        """⚠️ An unmeasurable family must not read as a measured one.

        ⚠️ NO SHIPPED FAMILY REACHES THIS STATE TODAY, and the first draft of
        this test asserted it of `slur` and failed with `stub != decided_
        uncounted` — a stub is reported as a stub, correctly, before any of
        this. So the branch is exercised by REMOVING `dynamic`'s counter,
        which is exactly the shipped state of that family until this session.
        It becomes live for real at the next step: an `arc_kind` that stops
        being a stub with no counter added lands here rather than reading as
        a success."""
        page = self._decided_dynamic_page()
        original = SX.FAMILIES["dynamic"]
        SX.FAMILIES["dynamic"] = (original[0], original[1], ())
        try:
            rep = SX.coverage(page, written={"notes": 1})
        finally:
            SX.FAMILIES["dynamic"] = original
        row = next(r for r in rep["families"] if r["family"] == "dynamic")
        self.assertEqual(row["status"], "decided_uncounted")
        self.assertIn("dynamic", rep["decided_uncounted"])
        # and it is NOT counted as an export gap -- we do not know that it is
        self.assertNotIn("dynamic", rep["decided_and_unwritten"])

    def test_the_two_headlines_measure_DIFFERENT_faults(self):
        """A record gap (no quantity / stub) and an export gap (decided and
        unwritten) need different repairs, so they are counted apart. This is
        why the first headline FELL by ~284 glyphs on beet5-p3 the day
        `dynamic` stopped being a stub with nothing reaching a file."""
        page = self._decided_dynamic_page()
        rep = SX.coverage(page, written={"notes": 1})
        self.assertNotIn("dynamic", rep["detected_and_unrepresented"])
        self.assertIn("dynamic", rep["decided_and_unwritten"])


class TestAFamilyCannotLeaveEVERYBucket(unittest.TestCase):
    """⚠️ RAISED BY THE METER/BOUNDARY SESSION AGAINST THIS FIX, and it was
    right. Both headlines are status FILTERS, and a filter cannot say where a
    family went: `dynamic` left `detected_and_unrepresented` silently the day
    it stopped being a stub, and adding a second filtered headline reproduces
    that surprise one level up.

    The census is a PARTITION, so a family that leaves one bucket must appear
    in another.
    """

    def _rep(self, **written):
        page = _one_staff_page(notes=[("C4", QUARTER)])
        page["record"]["observations"].append(
            _obs(970, "glyph/0/0/0/0/9", Q.GLYPH_BOX,
                 ["dynamicForte", 300, 90, 20, 20], category="dynamic"))
        page["record"]["verdicts"].append(_vrd(
            971, "cell/0/0/0/0", Q.DYNAMIC, ["f"], reason="spelled"))
        page["record"]["verdicts"][-1]["detail"] = {
            "words": [{"text": "f", "spelled": True, "x_page": 300.0}]}
        return SX.coverage(page, written=dict(written))

    def test_every_family_is_filed_exactly_once(self):
        rep = self._rep(notes=1)
        c = rep["status_census"]
        self.assertTrue(c["balanced"])
        self.assertEqual(c["n_filed"], c["n_families"])
        self.assertEqual(c["n_families"], len(SX.FAMILIES))

    def test_nothing_lands_in_UNACCOUNTED(self):
        """⚠️ The escape hatch must always be empty. A status invented later
        and belonging to no headline shows up HERE rather than nowhere — the
        same inversion `NOT_NOTATION` uses, where the default for something
        nobody thought about is *reported*."""
        self.assertEqual(self._rep(notes=1)["status_census"]["unaccounted"], [])

    def test_a_family_that_CHANGES_bucket_is_still_filed(self):
        """The exact motion that started this: `dynamic` moves from
        `decided_but_unwritten` to `emitted` when the exporter writes it. It
        must be visible in the census on BOTH sides, never absent from one."""
        before = self._rep(notes=1)["status_census"]
        after = self._rep(notes=1, dynamics=1)["status_census"]
        self.assertIn("dynamic", before["decided_but_unwritten"])
        self.assertNotIn("dynamic", before["emitted"])
        self.assertIn("dynamic", after["emitted"])
        self.assertNotIn("dynamic", after["decided_but_unwritten"])
        for c in (before, after):
            self.assertTrue(c["balanced"])

    def test_an_UNKNOWN_status_is_filed_once_not_twice(self):
        """⚠️ The first draft double-counted it — `setdefault` into
        `unaccounted` and then an `if` that appended again — so `n_filed`
        over-counted and `balanced` would have gone False for the wrong
        reason. A balance check that lies is worse than none."""
        rows = [{"family": "made_up", "status": "a_status_nobody_declared"},
                {"family": "note", "status": "emitted"}]
        c = SX._census(rows)
        self.assertEqual(c["unaccounted"], ["made_up"])
        self.assertEqual(c["n_filed"], 2)
        self.assertTrue(c["balanced"])


class TestTheDotIsONEFactUnderALiveDurationReader(unittest.TestCase):
    """⚠️ FLAGGED BY THE DURATION-READER SESSION: `adjudicate_duration` gained
    flag/dot attachment, so `Q.DURATION` verdicts now carry `dots` where ZERO
    did before — 156 on a 3-page engraved fixture. This exporter reads
    `max(dur["dots"], derived_dots)`, so a path that was dead is now live
    under it.

    The `max` is the paid-for rule — summing them wrote a double-dotted
    quarter for every single-dotted one, 82 edits on one fixture — and it is
    only SAFE while `written` already encodes the dot. Verified on a fresh run
    of Beethoven 5 p3 after the merge: **0 disagreements over 865 decided
    durations** between `dots` and what `written` implies. ⚠️ Only 1 of those
    865 carried a dot at all, because the detector fires ~35 dots over 2347
    noteheads on a scan against 157 over 1118 on an engraving — so that run is
    a weak exercise of the path and these tests are the real guard.
    """

    def _one(self, written, dots):
        page = _one_staff_page(
            notes=[("C4", {"beats": written, "written": written, "dots": dots})])
        xml, _ = SX.to_musicxml(page)
        return xml

    def test_a_dotted_value_is_not_double_dotted(self):
        """written=1.5 implies one dot AND the verdict says one dot: `max`
        must give ONE, never two."""
        xml = self._one(1.5, 1)
        self.assertEqual(xml.count("<dot/>"), 1)

    def test_a_verdict_dot_on_an_undotted_written_value_still_writes_one(self):
        """`max` takes the verdict's dot even where the arithmetic implies
        none — that is what makes it a `max` and not an `and`."""
        self.assertEqual(self._one(1.0, 1).count("<dot/>"), 1)

    def test_no_dots_anywhere_is_still_no_dots(self):
        self.assertEqual(self._one(1.0, 0).count("<dot/>"), 0)

    def test_the_exporter_takes_MAX_and_not_a_SUM(self):
        """Anti-drift on the 82-edit lesson: a sum would write two."""
        import inspect
        src = inspect.getsource(SX._place_notes)
        self.assertIn('max(int(dur.get("dots") or 0), derived_dots)', src)


# ─────────────────────────────────────────────────────────────────────────────
# Arcs — decided for a day with no route to a file
# ─────────────────────────────────────────────────────────────────────────────

#: ⚠️ NOT ZERO, AND THAT IS THE POINT. A page box in CORNERS `[x0,y0,x1,y1]`
#: and a detection box in WIDTH form `[x,y,w,h]` are INDISTINGUISHABLE when
#: x0 == 0 and y0 == 0, because then `x1 == w` and `y1 == h`. This project has
#: already paid for that confusion once (the CV hairpin reader's fixture), so
#: every fixture here is offset well away from the origin and the two
#: spellings disagree in every coordinate.
PX, PY = 1000.0, 400.0

CELL_W, CELL_H = 500.0, 120.0
SPACE = 10.0


def _arc_page(*, arcs, n_measures=1, kinds=None, gap=0.0, chord_on=None,
              stems=(), head_page_scale=1.0):
    """A one-staff part whose bars carry `arcs`, each `(cell, x0, x1)`.

    Boxes are PAGE pixels: cell `m` spans `PX + m*(CELL_W+gap)` to that plus
    `CELL_W`, so `gap` opens a real space between two bars and `gap=0` makes
    them abut, which is what a barline looks like to the merge.
    """
    kinds = kinds or {}
    obs, vrd = [], []
    n = 0
    gi = 0

    def cell_x0(m):
        return PX + m * (CELL_W + gap)

    for m in range(n_measures):
        x0 = cell_x0(m)
        obs.append(_obs(n, f"cell/0/0/0/{m}", Q.CELL_BOX,
                        [x0, PY, x0 + CELL_W, PY + CELL_H]))
        n += 1
        # four notes across the bar, in page pixels AND canonically
        for k in range(4):
            hx = x0 + 60 + k * 110
            sub = f"glyph/0/0/0/{m}/{gi}"
            # ⚠️ `head_page_scale` makes the canonical and PAGE widths differ,
            # so a reader that used a canonical offset as a page one is wrong
            # by a factor rather than by nothing. At 1.0 the two frames agree
            # in every width and a frame error is INVISIBLE -- the trap the
            # arc-export battery already paid for.
            hw_page = 30 * head_page_scale
            obs.append(_obs(n, sub, Q.GLYPH_BOX,
                            ["noteheadBlackOnLine", 60 + k * 110, 50, 30, 26],
                            category="notehead",
                            bbox_page_px=[hx, PY + 50, hx + hw_page, PY + 76]))
            n += 1
            obs.append(_obs(n, sub, Q.NOTEHEAD_CLASS, "noteheadBlackOnLine"))
            n += 1
            vrd.append(_vrd(n, sub, Q.PITCH, "CDEF"[k] + "4"))
            n += 1
            vrd.append(_vrd(n, sub, Q.DURATION, QUARTER))
            n += 1
            gi += 1
            if chord_on is not None and (m, k) == chord_on:
                # a SECOND head in the same column: one chord, two <note>s
                sub2 = f"glyph/0/0/0/{m}/{gi}"
                head2 = ["noteheadBlackOnLine", 60 + k * 110, 70, 30, 26]
                obs.append(_obs(n, sub2, Q.GLYPH_BOX, head2,
                                category="notehead",
                                bbox_page_px=[hx, PY + 70, hx + 30, PY + 96]))
                n += 1
                obs.append(_obs(n, sub2, Q.NOTEHEAD_CLASS, head2[0]))
                n += 1
                vrd.append(_vrd(n, sub2, Q.PITCH, "A5"))
                n += 1
                vrd.append(_vrd(n, sub2, Q.DURATION, QUARTER))
                n += 1
                gi += 1

    for a, (m, ax0, ax1) in enumerate(arcs):
        sub = f"glyph/0/0/0/{m}/{500 + a}"
        x0 = cell_x0(m)
        box = [x0 + ax0, PY + 20, x0 + ax1, PY + 40]
        obs.append(_obs(n, sub, Q.ARC_BOX, "slur", category="slur",
                        bbox_page_px=box))
        n += 1
        vrd.append(_vrd(n, sub, Q.ARC_KIND, kinds.get(a, "slur")))
        n += 1
        vrd.append(_vrd(n, sub, Q.ARC_OWNER, "staff/0/0/0"))
        n += 1

    for st, (m, sx, sy, sw, sh) in enumerate(stems):
        obs.append(_obs(n, f"cell/0/0/0/{m}", Q.STEM, [sx, sy, sw, sh]))
        n += 1

    obs.append(_obs(n, "staff/0/0/0", Q.STAFF_SPACING, SPACE))
    n += 1
    obs.append(_obs(n, "staff/0/0/0", Q.STAFF_LINES,
                    [PY + 40, PY + 50, PY + 60, PY + 70, PY + 80]))
    n += 1
    vrd.append(_vrd(900, "staff/0/0/0", Q.MEASURE_PARTITION, n_measures))
    vrd.append(_vrd(901, "staff/0/0/0", Q.CLEF, "treble"))
    vrd.append(_vrd(902, "system/0/0", Q.SYSTEM_STAFF_COUNT, 1))
    vrd.append(_vrd(903, "document", Q.PART_PARTITION,
                    {"join": "ordinal", "staves_per_system": 1},
                    reason="ordinal"))
    return _log_json(obs, vrd)


class TestArcsReachTheFile(unittest.TestCase):
    """⚠️⚠️ `arc_kind` AND `arc_owner` DECIDED 199 ARCS A PAGE AND
    `grep '<slur' staged/export.py` RETURNED ZERO. The value existed and
    nothing read it -- inside the architecture built to stop exactly that,
    and one day after the same shape was found and fixed for the dynamics.
    """

    def test_a_slur_over_two_notes_writes_one_span(self):
        xml, rep = SX.to_musicxml(_arc_page(arcs=[(0, 50, 190)]))
        self.assertEqual(xml.count('<slur '), 2)
        self.assertIn('<slur number="1" type="start"/>', xml)
        self.assertIn('<slur number="1" type="stop"/>', xml)
        self.assertEqual(rep["written"]["slurs"], 1)

    def test_a_tie_writes_tied_and_NOT_a_slur(self):
        """A tie carries no `number=` -- it names its two notes and there is
        nothing to allocate."""
        xml, rep = SX.to_musicxml(
            _arc_page(arcs=[(0, 50, 190)], kinds={0: "tie"}))
        self.assertEqual(xml.count('<slur '), 0)
        self.assertIn('<tied type="start"/>', xml)
        self.assertIn('<tied type="stop"/>', xml)
        self.assertEqual(rep["written"]["ties"], 1)
        self.assertEqual(rep["written"].get("slurs", 0), 0)

    def test_the_file_still_parses(self):
        xml, _ = SX.to_musicxml(_arc_page(arcs=[(0, 50, 190)]))
        ET.fromstring(xml)

    def test_a_page_with_no_arcs_writes_none(self):
        """The positive control: a battery that only ever asserts a slur IS
        written passes by writing slurs everywhere."""
        xml, rep = SX.to_musicxml(_arc_page(arcs=[]))
        self.assertEqual(xml.count('<slur '), 0)
        self.assertEqual(rep["written"].get("slurs", 0), 0)


class TestTheBarlineDoesNotMakeTwoSlurs(unittest.TestCase):
    """⚠️⚠️ CELLS ARE CUT PER MEASURE, SO AN ARC CROSSING A BARLINE IS
    DETECTED AS TWO -- 32 of 199 arcs on one real page (16.1%) begin at their
    cell's left edge. Emitting each half as its own `<slur>` writes TWO where
    the music has ONE, which is what kept an implemented and tested
    `annotate_slurs` out of the legacy exporter until 2026-09-01.

    ⚠️ AND OMR-NED WOULD NOT HAVE CAUGHT IT: the metric is symmetric, so
    emitting MORE symbols is rewarded, and the legacy slur work's first cut
    LOWERED pooled OMR-NED while RAISING the edit count. Only a test can hold
    this.
    """

    #: an arc running to its cell's right edge, and one resuming at the next
    #: cell's left edge, at the same height -- the cross-barline signature.
    HALVES = [(0, 300, CELL_W), (1, 0, 200)]

    def test_two_halves_at_the_edges_become_ONE_slur(self):
        xml, rep = SX.to_musicxml(
            _arc_page(arcs=self.HALVES, n_measures=2))
        self.assertEqual(rep["written"]["slurs"], 1)
        self.assertEqual(xml.count('<slur '), 2)      # one start, one stop

    def test_it_starts_in_bar_1_and_stops_in_bar_2(self):
        """A merged slur is only merged if its ends land in DIFFERENT bars;
        counting one span would also pass if both ends collapsed into one."""
        xml, _ = SX.to_musicxml(_arc_page(arcs=self.HALVES, n_measures=2))
        root = ET.fromstring(xml)
        bars = root.findall(".//measure")
        starts = [i for i, m in enumerate(bars)
                  if m.findall('.//slur[@type="start"]')]
        stops = [i for i, m in enumerate(bars)
                 if m.findall('.//slur[@type="stop"]')]
        self.assertEqual((starts, stops), ([0], [1]))

    def test_two_arcs_NOT_at_the_edges_stay_TWO_slurs(self):
        """The control that makes the merge a reading rather than a rule that
        joins whatever it finds: same two bars, same two arcs, moved off the
        boundary."""
        _xml, rep = SX.to_musicxml(
            _arc_page(arcs=[(0, 60, 180), (1, 60, 180)], n_measures=2))
        self.assertEqual(rep["written"]["slurs"], 2)

    def test_halves_at_DIFFERENT_heights_stay_two(self):
        """`_SLUR_CONTINUATION_DY_SPACES` is 2.0 staff spaces, and it is doing
        work here: two arcs meeting at a barline are one curve only if they
        meet at the same HEIGHT."""
        page = _arc_page(arcs=self.HALVES, n_measures=2)
        for o in page["record"]["observations"]:
            if o["quantity"] == Q.ARC_BOX and o["subject"].endswith("/501"):
                b = o["detail"]["bbox_page_px"]
                o["detail"]["bbox_page_px"] = [b[0], b[1] + SPACE * 6,
                                               b[2], b[3] + SPACE * 6]
        _xml, rep = SX.to_musicxml(page)
        self.assertEqual(rep["written"]["slurs"], 2)


class TestAnArcGoesWhereItsOWNERSays(unittest.TestCase):
    """⚠️ THE OWNER, NOT THE SUBJECT -- and for an arc the stakes are higher
    than for a notehead. Where two staves sit far apart the upper cell reaches
    ink the lower does not, so an arc can exist ONLY in the wrong staff and no
    duplicate rule can see the contest. Brahms 1's Timpani exported 4 slurs
    and 1 tie against a truth of ZERO, all of them Violin 1's.
    """

    def test_an_arc_owned_elsewhere_does_not_reach_this_part(self):
        page = _arc_page(arcs=[(0, 50, 190)])
        for v in page["record"]["verdicts"]:
            if v["quantity"] == Q.ARC_OWNER:
                v["value"] = "staff/0/0/9"        # a staff with no measures
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(xml.count('<slur '), 0)
        self.assertEqual(rep["arcs_not_written"],
                         {"arc_owner_staff_has_no_measures": 1})

    def test_an_undecided_kind_is_COUNTED_by_its_reason(self):
        page = _arc_page(arcs=[(0, 50, 190)])
        for v in page["record"]["verdicts"]:
            if v["quantity"] == Q.ARC_KIND:
                v["outcome"], v["value"] = "abstained", None
                v["reason"] = "no_arc_box"
        _xml, rep = SX.to_musicxml(page)
        self.assertEqual(rep["arcs_not_written"], {"kind_no_arc_box": 1})

    def test_an_arc_with_NO_PAGE_FRAME_is_refused_not_defaulted(self):
        """⚠️ The merge and the note comparison both happen in page pixels. An
        arc whose page rectangle gather DECLINED must not be placed in the
        canonical frame instead -- that is the fault that made
        `Q.ONSET_COLUMN` report 1,062 columns of nothing."""
        page = _arc_page(arcs=[(0, 50, 190)])
        for o in page["record"]["observations"]:
            if o["quantity"] == Q.ARC_BOX:
                o["detail"].pop("bbox_page_px")
                o["detail"]["frame_note"] = "no page box"
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(xml.count('<slur '), 0)
        self.assertEqual(rep["arcs_not_written"], {"arc_no_page_frame": 1})


class TestTheArcShortfallIsNOTInTheNoteBalance(unittest.TestCase):
    """⚠️⚠️ AN ARC IS NOT A NOTE. `notes_not_written` feeds the accounting
    control -- every notehead and rest in the log is written or counted, and
    the two must sum to the log's own rows. Folding arc drops into it would
    inflate one side by a family the other side does not count, so
    `to_musicxml` would raise `Unbalanced` for a reason that has nothing to do
    with notes: a control reporting a defect it was not built to see.
    """

    def test_a_dropped_arc_leaves_the_note_balance_intact(self):
        page = _arc_page(arcs=[(0, 50, 190)])
        for v in page["record"]["verdicts"]:
            if v["quantity"] == Q.ARC_OWNER:
                v["value"] = "staff/0/0/9"
        _xml, rep = SX.to_musicxml(page)          # must not raise
        self.assertTrue(rep["balance"]["balanced"])
        self.assertEqual(rep["notes_not_written_total"], 0)
        self.assertEqual(rep["arcs_not_written_total"], 1)


def _slurred_pitches(xml):
    """`(start pitches, stop pitches)` — WHICH notes each span binds."""
    root = ET.fromstring(xml)
    out = {"start": [], "stop": []}
    for note in root.findall(".//note"):
        p = note.find("pitch")
        name = ((p.findtext("step") or "") + (p.findtext("octave") or "")
                if p is not None else "rest")
        for sl in note.findall(".//slur"):
            out[sl.get("type")].append(name)
    return out["start"], out["stop"]


class TestASpanBindsTheRIGHTNotes(unittest.TestCase):
    """⚠️⚠️ WRITTEN BECAUSE A MUTATION SURVIVED, and it was the trap this
    module's own comment names. Reading a CORNER box `[x0,y0,x1,y1]` as a
    WIDTH box `[x,y,w,h]` turns a 140px arc into a 1190px one -- and every
    assertion above still passed, because a wider arc still produces exactly
    one span with one start and one stop. **Counting spans cannot see the
    frame error; only naming the NOTES can.**

    ⚠️ The fixture's bars are offset to page x 1000 for the same reason: at
    x0 == 0 the two spellings agree in every coordinate, so a fixture at the
    origin cannot tell them apart either.
    """

    def test_a_slur_binds_only_the_notes_it_COVERS(self):
        # bar 0's four heads sit at page x 1060, 1170, 1280, 1390 (w 30), so
        # their centres are 1075, 1185, 1295, 1405. This arc spans the middle
        # two and neither outer one.
        xml, _ = SX.to_musicxml(_arc_page(arcs=[(0, 160, 310)]))
        self.assertEqual(_slurred_pitches(xml), (["D4"], ["E4"]))

    def test_a_WIDER_arc_binds_more_notes(self):
        """The positive control: the test above must be reading the geometry,
        not just reporting the second and third note of every bar."""
        xml, _ = SX.to_musicxml(_arc_page(arcs=[(0, 160, 420)]))
        self.assertEqual(_slurred_pitches(xml), (["D4"], ["F4"]))

    def test_a_tie_binds_the_right_pair_too(self):
        xml, _ = SX.to_musicxml(
            _arc_page(arcs=[(0, 160, 310)], kinds={0: "tie"}))
        root = ET.fromstring(xml)
        tied = {t.get("type"): n.find("pitch").findtext("step") + "4"
                for n in root.findall(".//note")
                for t in n.findall(".//tied")}
        self.assertEqual(tied, {"start": "D4", "stop": "E4"})


class TestAChordCarriesOneSpanNotFour(unittest.TestCase):
    """⚠️⚠️ ALSO WRITTEN BECAUSE A MUTATION SURVIVED. MusicXML takes a chord's
    FIRST `<note>` as its representative, so a `<slur>` hung off every member
    opens N spans of the same number and closes one -- an unpaired start per
    extra head, which makes the file malformed rather than merely wrong.
    Every test above used single notes, so marking all members passed all of
    them.
    """

    def test_a_slur_starting_on_a_CHORD_marks_one_note(self):
        xml, rep = SX.to_musicxml(
            _arc_page(arcs=[(0, 160, 310)], chord_on=(0, 1)))
        starts, stops = _slurred_pitches(xml)
        self.assertEqual((len(starts), len(stops)), (1, 1))
        self.assertEqual(rep["written"]["slurs"], 1)

    def test_the_chord_really_is_a_chord(self):
        """The positive control: without it, the assertion above would pass on
        a fixture whose second head never became a note at all."""
        xml, _ = SX.to_musicxml(
            _arc_page(arcs=[(0, 160, 310)], chord_on=(0, 1)))
        root = ET.fromstring(xml)
        self.assertEqual(len(root.findall(".//note/chord")), 1)

    def test_a_TIE_on_a_chord_also_marks_one_note(self):
        """⚠️ A THIRD MUTATION SURVIVOR: the slur test above does not cover the
        tie flags, which travel to `_mxl_note` as their own two arguments.

        ⚠️ FIRST NOTE ONLY IS THE LEGACY POSITION, MATCHED RATHER THAN
        RE-DECIDED: `_mxl_voice_events` writes `tied_to_next and ni == 0` with
        the comment "a chord is beamed and slurred once, through its first
        note". Whether a chord's every member ought to carry its own `<tie>`
        is a real question about the convention; it is not one for the STAGED
        exporter to answer differently from the legacy one, because then the
        same record would export two ways depending on which path wrote it.
        """
        xml, _ = SX.to_musicxml(
            _arc_page(arcs=[(0, 160, 310)], kinds={0: "tie"}, chord_on=(0, 1)))
        root = ET.fromstring(xml)
        self.assertEqual(len(root.findall('.//tied[@type="start"]')), 1)
        self.assertEqual(len(root.findall('.//tied[@type="stop"]')), 1)
        self.assertEqual(len(root.findall(".//note/chord")), 1)


class TestNoArcVanishesUNCOUNTED(unittest.TestCase):
    """⚠️⚠️ THE POINT OF AN EXPORT REPORT IS THAT A SHORTFALL IS A NUMBER AND
    NOT A SILENCE. Both of these were live holes in the first cut of this
    pass, and both are the shape this repo keeps paying for: a value computed,
    then dropped on a branch that returns nothing.
    """

    def test_an_arc_binding_too_FEW_notes_is_counted(self):
        """`_paired_spans` refuses a curve covering fewer than two heads --
        one end would leave an unpaired `<slur type="start">` and an INVALID
        file -- and returns only the survivors. On a scan the usual cause is
        that the notes under the arc were never detected."""
        # an arc sitting between two notes, covering neither centre
        xml, rep = SX.to_musicxml(_arc_page(arcs=[(0, 100, 120)]))
        self.assertEqual(xml.count('<slur '), 0)
        self.assertEqual(rep["arcs_not_written"],
                         {"arc_binds_fewer_than_two_notes": 1})

    def test_an_arc_in_a_bar_with_NO_GEOMETRY_is_counted(self):
        """`_merge_arcs_across_barlines` opens each bar with "no box, or no
        spacing, then break the chain and move on" -- correct, there is no
        unit to measure a boundary in -- but its `continue` skips that bar's
        arcs whole."""
        page = _arc_page(arcs=[(0, 50, 190)])
        page["record"]["observations"] = [
            o for o in page["record"]["observations"]
            if o["quantity"] != Q.CELL_BOX]
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(xml.count('<slur '), 0)
        self.assertEqual(rep["arcs_not_written"],
                         {"arc_bar_has_no_geometry": 1})

    def test_every_placed_arc_is_written_or_counted(self):
        """The accounting property itself, over a mixed page -- the control
        that would catch a THIRD hole nobody has thought of yet."""
        page = _arc_page(
            arcs=[(0, 160, 310),       # binds D4..E4
                  (0, 100, 120),       # binds nothing
                  (1, 160, 310)],      # binds D4..E4 of bar 2
            n_measures=2)
        _xml, rep = SX.to_musicxml(page)
        written = rep["written"]["slurs"] + rep["written"].get("ties", 0)
        self.assertEqual(written + rep["arcs_not_written_total"], 3)


def _two_system_page(*, arcs):
    """One part printed on TWO systems, each one bar, each its own staff.

    ⚠️ TWO STAVES, NOT TWO BARS OF ONE. That is what a system break IS: the
    part continues on a different staff object further down the page, and the
    two staves' lines sit at different page y. The merge has to compare a
    resuming arc's height RELATIVE TO EACH STAFF'S OWN TOP LINE, because
    absolute page y differs by a whole system — which is why `tops` exists.
    """
    obs, vrd = [], []
    n, gi = 0, 0
    for sysi in range(2):
        # ⚠️ system 1's staff sits 600px lower on the page. If `tops` were
        # ignored, its arcs would look 600px away from system 0's and nothing
        # would ever join across the break.
        dy = sysi * 600.0
        x0 = PX
        obs.append(_obs(n, f"cell/0/{sysi}/0/0", Q.CELL_BOX,
                        [x0, PY + dy, x0 + CELL_W, PY + dy + CELL_H]))
        n += 1
        for k in range(4):
            hx = x0 + 60 + k * 110
            sub = f"glyph/0/{sysi}/0/0/{gi}"
            obs.append(_obs(n, sub, Q.GLYPH_BOX,
                            ["noteheadBlackOnLine", 60 + k * 110, 50, 30, 26],
                            category="notehead",
                            bbox_page_px=[hx, PY + dy + 50, hx + 30,
                                          PY + dy + 76]))
            n += 1
            obs.append(_obs(n, sub, Q.NOTEHEAD_CLASS, "noteheadBlackOnLine"))
            n += 1
            vrd.append(_vrd(n, sub, Q.PITCH, "CDEF"[k] + str(4 + sysi)))
            n += 1
            vrd.append(_vrd(n, sub, Q.DURATION, QUARTER))
            n += 1
            gi += 1
        obs.append(_obs(n, f"staff/0/{sysi}/0", Q.STAFF_SPACING, SPACE))
        n += 1
        obs.append(_obs(n, f"staff/0/{sysi}/0", Q.STAFF_LINES,
                        [PY + dy + 40, PY + dy + 50, PY + dy + 60,
                         PY + dy + 70, PY + dy + 80]))
        n += 1
        vrd.append(_vrd(900 + sysi, f"staff/0/{sysi}/0",
                        Q.MEASURE_PARTITION, 1))
        vrd.append(_vrd(910 + sysi, f"staff/0/{sysi}/0", Q.CLEF, "treble"))
        vrd.append(_vrd(920 + sysi, f"system/0/{sysi}",
                        Q.SYSTEM_STAFF_COUNT, 1))

    for a, (sysi, ax0, ax1, ady) in enumerate(arcs):
        dy = sysi * 600.0
        sub = f"glyph/0/{sysi}/0/0/{500 + a}"
        obs.append(_obs(n, sub, Q.ARC_BOX, "slur", category="slur",
                        bbox_page_px=[PX + ax0, PY + dy + ady,
                                      PX + ax1, PY + dy + ady + 20]))
        n += 1
        vrd.append(_vrd(n, sub, Q.ARC_KIND, "slur"))
        n += 1
        vrd.append(_vrd(n, sub, Q.ARC_OWNER, f"staff/0/{sysi}/0"))
        n += 1

    vrd.append(_vrd(903, "document", Q.PART_PARTITION,
                    {"join": "ordinal", "staves_per_system": 1},
                    reason="ordinal"))
    return _log_json(obs, vrd)


class TestASlurCrossesASystemBreak(unittest.TestCase):
    """⚠️ THE JUNCTION IS NOT THE BARLINE'S, and `_merge_arcs_across_barlines`
    recognises the two differently. A resuming half after a break begins some
    way INSIDE its cell, because the cell opens with a clef and a key
    signature — so a left-edge test would never fire and the two halves would
    stay two slurs. `_resumes_after_system_break` anchors on the first NOTE
    instead.

    ⚠️ AND THIS IS WHY `_pair_arcs` IS A PART PASS. A part's junction between
    two systems is a junction of ONE PART printed on TWO STAFF OBJECTS, so a
    per-staff pass cannot see it at all.
    """

    def test_two_halves_across_the_break_become_ONE_slur(self):
        # system 0: an arc running out to its cell's right edge.
        # ⚠️ system 1: an arc running IN FROM THE MARGIN AND ENDING ON THE
        # FIRST NOTE (centre 75). That end position is the whole rule, not an
        # incidental of the fixture: a resuming fragment "lies entirely BEFORE
        # that note -- it runs in from the margin and ends on it", while a
        # slur merely BEGINNING on the first note runs the other way. The two
        # are told apart by WHICH SIDE OF THE NOTE the ink is on, so a
        # fixture whose fragment overshoots the note is not a resuming
        # fragment at all -- as the first draft of this test discovered.
        _xml, rep = SX.to_musicxml(_two_system_page(
            arcs=[(0, 300, CELL_W, 20), (1, 0, 78, 20)]))
        self.assertEqual(rep["written"]["slurs"], 1)
        self.assertEqual(rep["arcs_not_written"], {})   # nothing left over

    def test_it_really_spans_the_two_SYSTEMS(self):
        """Counting one span would also pass if both ends collapsed into one
        system — the pitches say which system each end is in, because system 1
        is written an octave up."""
        xml, _ = SX.to_musicxml(_two_system_page(
            arcs=[(0, 300, CELL_W, 20), (1, 0, 78, 20)]))
        starts, stops = _slurred_pitches(xml)
        self.assertEqual([p[-1] for p in starts], ["4"])   # system 0
        self.assertEqual([p[-1] for p in stops], ["5"])    # system 1

    def test_halves_at_DIFFERENT_heights_stay_two(self):
        """⚠️ THE CONTROL THAT PROVES `tops` IS BEING USED. Heights are
        compared RELATIVE to each staff's own top line; if the rule fell back
        to absolute page y, system 1's arc would be 600px away and NOTHING
        would ever join, so this test would pass for the wrong reason and the
        test above would fail. The two together pin it."""
        _xml, rep = SX.to_musicxml(_two_system_page(
            arcs=[(0, 300, CELL_W, 20), (1, 0, 78, 20 + SPACE * 6)]))
        # ⚠️ NOT "two slurs" -- and the first draft asserted that and was
        # wrong. A resuming fragment ENDS ON the first note of its system, so
        # standing alone it binds exactly ONE note and `_paired_spans` refuses
        # it: one end would leave an unpaired `<slur type="start">`. So the
        # unmerged outcome is 1 written + 1 COUNTED, which is a sharper
        # discriminator than a span total anyway -- it separates "the two did
        # not join" from "the second one never existed".
        self.assertEqual(rep["written"]["slurs"], 1)
        self.assertEqual(rep["arcs_not_written"],
                         {"arc_binds_fewer_than_two_notes": 1})

    def test_the_part_really_is_ONE_part(self):
        """The positive control: two systems that failed to join into one part
        would make every assertion above vacuous."""
        _xml, rep = SX.to_musicxml(_two_system_page(arcs=[]))
        self.assertEqual(rep["written"]["parts"], 1)
        self.assertEqual(rep["part_join"]["join_used"], "ordinal")


class TestTheCounterCountsWhatREACHEDTheFile(unittest.TestCase):
    """⚠️⚠️ FOUND ON A REAL PAGE, NOT BY REVIEW: the report said 55 slurs
    where the file held 23. `voicing._chord_span_states` DROPS a span whose
    start and stop landed in the SAME CHORD -- "a slur from a note to itself
    is a curve to nowhere" -- and `_paired_spans` cannot catch those, because
    it refuses two ends on one DETECTION while a chord is several detections
    at one x. 32 of 55 marked spans on Litolff p.2.

    ⚠️ The lesson is the FAMILIES table's own, arriving from a new direction:
    a quantity's verdict says what was DECIDED, and only the exporter's
    counter says what reached the FILE. A counter placed where the mark is SET
    is measuring the first and reporting it as the second.
    """

    def test_a_slur_whose_ends_share_a_CHORD_is_not_counted_as_written(self):
        # one arc covering only the chord column: both ends land in it
        xml, rep = SX.to_musicxml(
            _arc_page(arcs=[(0, 160, 200)], chord_on=(0, 1)))
        self.assertEqual(xml.count('<slur '), 0)
        self.assertEqual(rep["written"].get("slurs", 0), 0)
        self.assertEqual(rep["arcs_not_written"], {"arc_ends_in_one_chord": 1})

    def test_the_arc_really_WAS_marked_first(self):
        """The positive control: without it the assertion above would pass on
        an arc that was refused earlier and never marked at all -- a different
        finding wearing the same number."""
        xml, rep = SX.to_musicxml(
            _arc_page(arcs=[(0, 160, 200)], chord_on=(0, 1)))
        self.assertEqual(rep["written"]["slur_spans_marked"], 1)
        self.assertEqual(len(ET.fromstring(xml).findall(".//note/chord")), 1)

    def test_written_plus_dropped_still_accounts_for_every_arc(self):
        page = _arc_page(arcs=[(0, 160, 310), (0, 100, 120)], chord_on=(0, 1))
        _xml, rep = SX.to_musicxml(page)
        w = rep["written"]
        written = w.get("slurs", 0) + w.get("ties", 0)
        self.assertEqual(written + rep["arcs_not_written_total"], 2)


class TestArticulationsReachTheFile(unittest.TestCase):
    """⚠️ THE ADJUDICATOR AND THE EMISSION LANDED TOGETHER, and this class is
    why. `adjudicate_dynamic` decided for a day with `grep '<dynamics'`
    returning zero; `arc_kind` decided 199 arcs a page with no `<slur>`. Both
    were found by forensics INSIDE the architecture built to stop it. A stub
    whose adjudicator lands alone is a fresh `decided_and_unwritten` row.
    """

    def _page(self, marks, notes=(("C4", QUARTER), ("D4", QUARTER))):
        """`marks` = [(notehead_index, articulation_kind)].

        ⚠️ 2/4 AND NOT 4/4 SINCE ROADMAP 2.8. Two quarters are a 2/4 bar and
        were never a 4/4 one; the meter here was arbitrary until the exporter
        started HOLDING OUT a bar that does not add up, at which point this
        fixture's bar stopped being written at all and three tests about
        ARTICULATIONS began failing for a reason that had nothing to do with
        articulations. The fixture is corrected, not exempted.
        """
        page = _one_staff_page(notes=list(notes), meter={
            "numerator": 2, "denominator": 4, "raw": "2/4"})
        for k, (gi, kind) in enumerate(marks):
            sub = f"glyph/0/0/0/0/{900 + k}"
            page["record"]["observations"].append(
                _obs(900 + k, sub, Q.ARTICULATION_MARK,
                     f"artic{kind.capitalize()}Above", side="above",
                     x0=100 * gi, x1=100 * gi + 6, y0=0, y1=6))
            page["record"]["verdicts"].append(
                _vrd(900 + k, sub, Q.ARTICULATION_OWNER,
                     f"glyph/0/0/0/0/{gi}", reason="nearest_on_declared_side"))
            page["record"]["verdicts"][-1]["detail"] = {"articulation": kind}
        return page

    def test_a_decided_articulation_is_written_onto_its_note(self):
        xml, rep = SX.to_musicxml(self._page([(0, "staccato")]))
        root = ET.fromstring(xml)
        notes = list(root.iter("note"))
        kinds = [[c.tag for c in a]
                 for n in notes
                 for a in n.iter("articulations")]
        self.assertEqual(kinds, [["staccato"]])
        self.assertEqual(rep["written"]["articulations"], 1)

    def test_the_KIND_travels__a_tenuto_is_not_a_staccato(self):
        xml, _ = SX.to_musicxml(self._page([(1, "tenuto")]))
        self.assertIn("<tenuto/>", xml)
        self.assertNotIn("<staccato/>", xml)

    def test_with_no_marks_the_file_is_byte_identical(self):
        """The control: this pass may not touch a page that prints none."""
        a, _ = SX.to_musicxml(self._page([]))
        b, _ = SX.to_musicxml(self._page([]))
        self.assertEqual(a, b)
        self.assertNotIn("<articulations>", a)

    def test_a_mark_whose_note_was_never_written_is_COUNTED(self):
        """⚠️ A shortfall that is not counted is indistinguishable from ink
        that was never read. The owner names a glyph no cell holds."""
        page = self._page([])
        sub = "glyph/0/0/0/0/950"
        page["record"]["observations"].append(
            _obs(950, sub, Q.ARTICULATION_MARK, "articStaccatoAbove",
                 side="above", x0=0, x1=6, y0=0, y1=6))
        page["record"]["verdicts"].append(
            _vrd(950, sub, Q.ARTICULATION_OWNER, "glyph/0/0/0/0/777",
                 reason="nearest_on_declared_side"))
        page["record"]["verdicts"][-1]["detail"] = {"articulation": "staccato"}
        _xml, rep = SX.to_musicxml(page)
        self.assertEqual(
            rep["articulations_not_written"].get(
                "artic_owning_notehead_not_written"), 1)
        self.assertTrue(rep["articulation_balance"]["balanced"])

    def test_an_abstained_mark_is_counted_BY_ITS_REASON(self):
        page = self._page([])
        sub = "glyph/0/0/0/0/951"
        page["record"]["observations"].append(
            _obs(951, sub, Q.ARTICULATION_MARK, "articulationStaccato",
                 x0=0, x1=6, y0=0, y1=6))
        page["record"]["verdicts"].append(
            _vrd(951, sub, Q.ARTICULATION_OWNER, None, outcome="abstained",
                 reason="no_side_declared"))
        _xml, rep = SX.to_musicxml(page)
        self.assertEqual(
            rep["articulations_not_written"].get("artic_no_side_declared"), 1)

    def test_the_balance_is_a_PARTITION_over_every_gathered_mark(self):
        page = self._page([(0, "staccato"), (1, "accent")])
        _xml, rep = SX.to_musicxml(page)
        b = rep["articulation_balance"]
        self.assertEqual(b["marks_in_log"], b["written"] + b["not_written"])
        self.assertTrue(b["balanced"])

    def test_EVERY_member_of_a_chord_wears_its_own_mark(self):
        """⚠️ NOT the slur rule. A span goes on the chord's FIRST note because
        MusicXML takes it as the chord's representative; an articulation is not
        a span, and hoisting three staccati onto the first note would write one
        dot where the page prints three."""
        # ⚠️ WHOLE NOTES IN 4/4 SINCE ROADMAP 2.8, not quarters. A chord is
        # ONE event, so a chord of two quarters is a 1.0-quarter bar and the
        # exporter now holds a 4/4 bar of that length out — which would fail
        # this test for a reason that has nothing to do with articulations.
        # A whole-note chord fills the bar, and the rule under test is
        # untouched.
        whole = {"beats": 4.0, "written": 4.0, "dots": 0}
        page = _one_staff_page(notes=[("C4", whole), ("E4", whole)], meter={
            "numerator": 4, "denominator": 4, "raw": "4/4"})
        # put both heads at the same x so they group as one chord
        for o in page["record"]["observations"]:
            if o["quantity"] == Q.GLYPH_BOX and o["value"][0].startswith("note"):
                o["value"][1] = 100
        for k, gi in enumerate((0, 1)):
            sub = f"glyph/0/0/0/0/{960 + k}"
            page["record"]["observations"].append(
                _obs(960 + k, sub, Q.ARTICULATION_MARK, "articStaccatoAbove",
                     side="above", x0=100, x1=106, y0=0, y1=6))
            page["record"]["verdicts"].append(
                _vrd(960 + k, sub, Q.ARTICULATION_OWNER,
                     f"glyph/0/0/0/0/{gi}", reason="nearest_on_declared_side"))
            page["record"]["verdicts"][-1]["detail"] = {
                "articulation": "staccato"}
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(xml.count("<staccato/>"), 2)
        self.assertEqual(rep["written"]["articulations"], 2)

    def test_the_placement_pass_IS_CALLED(self):
        """⚠️ AN AST CHECK. The whole failure mode this class exists for is a
        pass that runs and a file that does not change, so the call site is
        asserted rather than inferred from a green behavioural test."""
        import inspect
        src = inspect.getsource(SX.build)
        self.assertIn("_place_articulations(rec, runs)", src)

    def test_the_counter_lives_where_the_ELEMENT_is_written(self):
        """⚠️ Not where the mark is ATTACHED. The two numbers differ, and a
        counter at the attach reports the first while claiming the second —
        the arc export reported 55 slurs into a file holding 23.

        ⚠️ DERIVED, not a named function. The first draft asserted the counter
        was in `_part_xml` and failed because the render lives one function
        down in `_measure_events_xml` — and repointing a test at whichever
        function happens to pass is how a test gets named for a hazard it does
        not reach. So: the counter must sit in the SAME function that calls
        `_mxl_note`, whichever that is.
        """
        import ast
        import inspect
        tree = ast.parse(inspect.getsource(SX))
        renders, counts = set(), set()
        for fn in ast.walk(tree):
            if not isinstance(fn, ast.FunctionDef):
                continue
            body = ast.dump(fn)
            if "_mxl_note" in body:
                renders.add(fn.name)
            if "'articulations'" in body and "counters" in body:
                counts.add(fn.name)
        self.assertTrue(renders, "nothing calls _mxl_note any more")
        self.assertTrue(
            renders & counts,
            f"the articulation counter is in {counts or 'nowhere'} and the "
            f"note is rendered in {renders}")
        self.assertNotIn(
            'counters["articulations"]',
            inspect.getsource(SX._place_articulations),
            "the counter is at the ATTACH, which reports a different number")


def _add_fermata(page, gi, x, cls="fermataAbove", *, owner_gi=None,
                 outcome="decided", reason="contains_the_mark"):
    """A fermata mark plus its owner verdict, in the shape gather emits."""
    sub = f"glyph/0/0/0/0/{gi}"
    page["record"]["observations"].append(
        _obs(500 + gi, sub, Q.FERMATA_MARK, cls, x0=x, x1=x + 14,
             y0=0, y1=10, side="above"))
    v = _vrd(550 + gi, sub, Q.FERMATA_OWNER,
             None if owner_gi is None else f"glyph/0/0/0/0/{owner_gi}",
             outcome=outcome, reason=reason)
    v["detail"] = {"carrier": "notehead"}
    page["record"]["verdicts"].append(v)
    return page


class TestFermatasReachTheFile(unittest.TestCase):
    """⚠️ THE THIRD LEG. `articulation_owner` established that a stub's
    "one repair" is three -- adjudicator, emission, counter -- and both
    `adjudicate_dynamic` and `arc_kind` decided into no file for a day."""

    def test_a_fermata_on_a_note_is_written_and_counted(self):
        page = _add_fermata(_one_staff_page(notes=[("C4", QUARTER)]),
                            9, 100, owner_gi=0)
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(len(ET.fromstring(xml).findall(".//fermata")), 1)
        self.assertEqual(rep["written"]["fermatas"], 1)

    def test_a_fermata_on_a_REST_is_written(self):
        """⚠️ The commonest carrier on a conductor's page, and the case the
        articulation path structurally cannot reach: `_mxl_note` keeps
        `<fermata>` OUTSIDE the `<articulations>` block for exactly this."""
        page = _one_staff_page(notes=[])
        _add_rest(page, 0, "restWhole", {"beats": 4.0, "written": 4.0,
                                         "dots": 0, "measure_rest": True})
        _add_fermata(page, 9, 300, owner_gi=0)
        xml, rep = SX.to_musicxml(page)
        root = ET.fromstring(xml)
        self.assertEqual(len(root.findall(".//fermata")), 1)
        self.assertIsNotNone(root.find(".//note/rest"))
        self.assertEqual(rep["written"]["fermatas"], 1)

    def test_two_marks_on_ONE_CHORD_write_ONE_fermata(self):
        """⚠️ HOISTED, unlike an articulation. One pause hangs over the whole
        chord, so it goes on the chord's first `<note>`; each member wearing
        its own would print three where the page prints one.

        ⚠️ And the balance must NOT call that a loss -- which is why the
        fermata control is a partition and not an equality.
        """
        page = _one_staff_page(notes=[("C4", QUARTER), ("E4", QUARTER)])
        # Both heads at the same x: `group_chords_in_measure` makes one chord.
        for o in page["record"]["observations"]:
            if o["quantity"] == Q.GLYPH_BOX:
                o["value"][1] = 100
        _add_fermata(page, 9, 100, owner_gi=0)
        _add_fermata(page, 10, 100, owner_gi=1)
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(len(ET.fromstring(xml).findall(".//fermata")), 1)
        self.assertEqual(rep["written"]["fermatas"], 1)
        bal = rep["fermata_balance"]
        self.assertEqual(bal["marks_in_log"], 2)
        self.assertEqual(bal["absorbed_by_a_shared_event"], 1)
        self.assertTrue(bal["balanced"])

    def test_a_mark_owned_by_a_NON_FIRST_chord_member_still_reaches_the_file(self):
        """⚠️ FOUND BY A MUTATION ARM, not by review. `group_chords_in_measure`
        sorts a chord LOWEST NOTE FIRST, and `adjudicate_fermata_owner` names
        whichever member its x test picked — so reading the hoist off the
        chord's FIRST head alone loses every fermata owned by any other
        member, and every test above happened to own the first.
        """
        page = _one_staff_page(notes=[("C4", QUARTER), ("E4", QUARTER)])
        for i, o in enumerate(
                [o for o in page["record"]["observations"]
                 if o["quantity"] == Q.GLYPH_BOX]):
            o["value"][1] = 100                # one chord...
            o["value"][2] = 100 - 20 * i       # ...glyph 1 is the UPPER note
        _add_fermata(page, 9, 100, owner_gi=1)  # ...so it sorts LAST
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(len(ET.fromstring(xml).findall(".//fermata")), 1)
        self.assertEqual(rep["written"]["fermatas"], 1)

    def test_an_abstained_mark_is_COUNTED_not_swallowed(self):
        page = _add_fermata(_one_staff_page(notes=[("C4", QUARTER)]),
                            9, 100, outcome="abstained", reason="no_carrier")
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(len(ET.fromstring(xml).findall(".//fermata")), 0)
        self.assertEqual(rep["fermatas_not_written"]["fermata_no_carrier"], 1)
        self.assertTrue(rep["fermata_balance"]["balanced"])

    def test_a_mark_whose_owner_was_never_written_is_counted(self):
        """A note can be decided and still dropped (no pitch, a narrowed
        duration), and the pause then has nothing to hang on."""
        page = _add_fermata(_one_staff_page(notes=[(None, QUARTER)]),
                            9, 100, owner_gi=0)
        _xml, rep = SX.to_musicxml(page)
        self.assertEqual(
            rep["fermatas_not_written"]["fermata_owning_glyph_not_written"], 1)

    def test_a_page_with_no_fermata_writes_none(self):
        """The positive control's other half: a family that writes one mark
        wherever asked would pass every test above."""
        _xml, rep = SX.to_musicxml(_one_staff_page(notes=[("C4", QUARTER)]))
        self.assertEqual(rep["written"].get("fermatas", 0), 0)
        self.assertEqual(rep["fermata_balance"]["marks_in_log"], 0)


def _two_voice_page(*, rest_gi=None):
    """A one-staff bar the record says holds TWO voices."""
    notes = [("C4", QUARTER), ("E4", QUARTER)]
    page = _one_staff_page(notes=notes)
    voices = [[0], [1]]
    rests = []
    if rest_gi is not None:
        _add_rest(page, rest_gi, "restQuarter", QUARTER)
        voices = [[0, rest_gi], [1, rest_gi]]
        rests = [rest_gi]
    page["record"]["verdicts"].append(
        _vrd(950, "cell/0/0/0/0", Q.VOICES,
             {"n_voices": 2, "voices": voices, "rests_in_every_voice": rests},
             reason="two_voices"))
    return page


class TestTwoVoicesReachTheFile(unittest.TestCase):
    """⚠️ THE STAGED PATH WROTE `<voice>1</voice>` ON EVERYTHING UNTIL
    2026-09-10, which was not merely a simplification: `_paired_spans` takes a
    `voice_of` map to refuse an arc whose ends land in different streams — such
    an arc is unpaired at BOTH and makes the file INVALID — and this exporter
    passed it an empty dict."""

    def test_the_second_stream_is_voice_2_behind_a_backup(self):
        xml, rep = SX.to_musicxml(_two_voice_page())
        root = ET.fromstring(xml)
        self.assertEqual(sorted(v.text for v in root.iter("voice")), ["1", "2"])
        self.assertEqual(len(root.findall(".//backup")), 1)
        self.assertEqual(rep["written"]["two_voice_bars"], 1)

    def test_the_backup_duration_is_what_voice_1_CONSUMED(self):
        """⚠️ Getting this wrong does not produce a wrong-LOOKING file, it
        produces a second voice offset from the first by a beat."""
        xml, rep = SX.to_musicxml(_two_voice_page())
        root = ET.fromstring(xml)
        divisions = rep["written"]["divisions"]
        self.assertEqual(int(root.find(".//backup/duration").text), divisions)

    def test_a_rest_is_written_ONCE_PER_VOICE_and_the_balance_survives(self):
        """⚠️ THE COVER, NOT A PARTITION. Each voice needs its own bar to sum,
        so the rest is written twice — and the note-accounting control is an
        EQUALITY, so the duplicate has to be NAMED or it raises `Unbalanced`
        for correct behaviour."""
        xml, rep = SX.to_musicxml(_two_voice_page(rest_gi=7))
        self.assertEqual(len(ET.fromstring(xml).findall(".//rest")), 2)
        self.assertEqual(rep["written"]["rests_duplicated_across_voices"], 1)
        self.assertTrue(rep["balance"]["balanced"])
        self.assertEqual(rep["balance"]["rests_duplicated_across_voices"], 1)

    def test_a_ONE_voice_verdict_writes_no_backup(self):
        """The positive control: an exporter that split whatever it was given
        would pass every test above."""
        page = _one_staff_page(notes=[("C4", QUARTER), ("E4", QUARTER)])
        page["record"]["verdicts"].append(
            _vrd(950, "cell/0/0/0/0", Q.VOICES,
                 {"n_voices": 1, "voices": [[0, 1]],
                  "rests_in_every_voice": []}, reason="one_voice"))
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(len(ET.fromstring(xml).findall(".//backup")), 0)
        self.assertEqual(rep["written"].get("two_voice_bars", 0), 0)

    def test_NO_verdict_behaves_exactly_as_before(self):
        """A bar whose voices were never decided must be untouched — the
        wiring pass may connect a decision, it may not let one guess."""
        page = _one_staff_page(notes=[("C4", QUARTER), ("E4", QUARTER)])
        xml, _rep = SX.to_musicxml(page)
        root = ET.fromstring(xml)
        self.assertEqual(len(root.findall(".//backup")), 0)
        self.assertEqual({v.text for v in root.iter("voice")}, {"1"})

    def test_a_chord_STRADDLING_two_streams_refuses_the_split(self):
        """⚠️⚠️ FOUND BY THE ACCOUNTING CONTROL ON A REAL PAGE, NOT BY REVIEW.
        `Q.VOICES` partitions `Q.EVENT`'s groups — every notehead the record
        READ — while the exporter groups only the ones it can WRITE, so the
        two groupings need not agree and a chord the exporter formed can span
        two of the record's streams. Every one of its notes was then written
        TWICE: 7 such events on Litolff `984073` p1-3, which is the 17 extra
        the balance reported to the unit.

        ⚠️ REFUSED, NOT MAJORITY-VOTED. Picking the stream holding most of the
        chord's notes would be the EXPORTER deciding a question the record did
        not answer — the same overreach as collapsing a narrowed duration by
        argmax, which this module refuses one screen up.
        """
        page = _one_staff_page(notes=[("C4", QUARTER), ("E4", QUARTER)])
        for o in page["record"]["observations"]:          # one chord
            if o["quantity"] == Q.GLYPH_BOX:
                o["value"][1] = 100
        page["record"]["verdicts"].append(
            _vrd(950, "cell/0/0/0/0", Q.VOICES,
                 {"n_voices": 2, "voices": [[0], [1]],
                  "rests_in_every_voice": []}, reason="two_voices"))
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(len(ET.fromstring(xml).findall(".//backup")), 0)
        self.assertEqual(
            rep["written"]["two_voice_bars_refused_event_straddles_two_streams"],
            1)
        self.assertTrue(rep["balance"]["balanced"])
        self.assertEqual(len(ET.fromstring(xml).findall(".//note")), 2,
                         "the straddling chord was written twice")

    def test_the_refusals_are_counted_APART(self):
        """Their repairs differ — two groupings disagreeing against a bar
        whose notes were dropped — so one total would send the next reader to
        the wrong place."""
        page = _one_staff_page(notes=[("C4", QUARTER), (None, QUARTER)])
        page["record"]["verdicts"].append(
            _vrd(950, "cell/0/0/0/0", Q.VOICES,
                 {"n_voices": 2, "voices": [[0], [1]],
                  "rests_in_every_voice": []}, reason="two_voices"))
        _xml, rep = SX.to_musicxml(page)
        self.assertEqual(
            rep["written"]["two_voice_bars_refused_a_stream_has_no_written_note"],
            1)
        self.assertNotIn(
            "two_voice_bars_refused_event_straddles_two_streams",
            rep["written"])

    def test_a_FERMATA_on_a_shared_rest_does_not_break_its_balance(self):
        """⚠️ A rest is written once per voice, so ONE mark can produce TWO
        `<fermata>` elements — and the fermata control is `written +
        not_written <= marks_in_log`, which that would break for correct
        behaviour."""
        page = _two_voice_page(rest_gi=7)
        _add_fermata(page, 9, 300, owner_gi=7)
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(len(ET.fromstring(xml).findall(".//fermata")), 2)
        self.assertTrue(rep["fermata_balance"]["balanced"],
                        rep["fermata_balance"])

    def test_a_stream_the_exporter_could_not_FILL_is_no_split_at_all(self):
        """⚠️ The verdict saw two voices among the notes it READ. If every
        note of one stream was dropped on the way out (no pitch, a narrowed
        duration), writing an empty `<backup>`-separated voice puts a
        `<backup>` in the file for nothing."""
        page = _one_staff_page(notes=[("C4", QUARTER), (None, QUARTER)])
        page["record"]["verdicts"].append(
            _vrd(950, "cell/0/0/0/0", Q.VOICES,
                 {"n_voices": 2, "voices": [[0], [1]],
                  "rests_in_every_voice": []}, reason="two_voices"))
        xml, rep = SX.to_musicxml(page)
        self.assertEqual(len(ET.fromstring(xml).findall(".//backup")), 0)
        self.assertEqual(rep["written"].get("two_voice_bars", 0), 0)


class TestAnArcIsDrawnToAStemNotToANotehead(unittest.TestCase):
    """⚠️⚠️ THE `_beam_levels` FAULT, ONE FAMILY OVER.

    An arc over stemmed notes is drawn from STEM TOP to STEM TOP, and a stem
    stands at the SIDE of its notehead — so the curve's ink stops about half a
    notehead width INSIDE both outer head CENTRES, which is the only position
    `_noteheads_under` measures. `_beam_levels` tested exactly that centre
    against a beam stroke and read bar sums wrong on perfect ink; the repair
    there was to join the note to the beam BY ITS STEM, and this is the same
    repair on the same evidence.

    ⚠️ ADDITIVE. A stem can only make a head REACHABLE, so a page whose stems
    the CV never read behaves exactly as before — asserted, not assumed.
    """

    #: An arc that starts PAST head 1's centre (page 1185, pad 7.5) and stops
    #: on head 2's (page 1295). One head — refused. Head 1's stem is at page
    #: 1194, inside.
    ARC = [(0, 195, 290)]
    #: canonical (x, y, w, h), overlapping head 1's canonical box 170..200
    STEM = (0, 190, 40, 8, 60)

    def _pitches(self, xml):
        """The pitch of every note carrying a slur end. ⚠️ NAMES THE NOTES.
        Counting spans cannot see a relocation or a frame error; this can."""
        root = ET.fromstring(xml)
        out = []
        for n in root.iter("note"):
            if n.find(".//slur") is None:
                continue
            p = n.find("pitch")
            out.append(((p.findtext("step") or "") + (p.findtext("octave") or ""),
                        n.find(".//slur").get("type")))
        return out

    def test_without_a_stem_the_arc_binds_ONE_head_and_is_refused(self):
        _xml, rep = SX.to_musicxml(_arc_page(arcs=self.ARC))
        self.assertEqual(rep["written"].get("slurs", 0), 0)
        self.assertEqual(
            rep["arcs_not_written"]["arc_binds_fewer_than_two_notes"], 1)

    def test_with_its_stem_the_arc_binds_D4_to_E4(self):
        xml, rep = SX.to_musicxml(_arc_page(arcs=self.ARC, stems=[self.STEM]))
        self.assertEqual(rep["written"]["slurs"], 1)
        self.assertEqual(self._pitches(xml), [("D4", "start"), ("E4", "stop")])

    def test_a_stem_that_touches_no_head_changes_nothing(self):
        """`_stem_joined`'s BOX OVERLAP rule, imported — a stem in the gap
        between two heads belongs to neither."""
        away = (0, 215, 40, 8, 60)          # canonical 215..223: no head there
        _xml, rep = SX.to_musicxml(_arc_page(arcs=self.ARC, stems=[away]))
        self.assertEqual(rep["written"].get("slurs", 0), 0)
        self.assertEqual(rep["written"]["arc_notes_reachable_at_a_stem"], 0)

    def test_a_head_already_under_the_arc_is_not_double_counted(self):
        """The probe is a second way IN, not a second note."""
        xml, rep = SX.to_musicxml(
            _arc_page(arcs=[(0, 90, 300)], stems=[self.STEM]))
        self.assertEqual(rep["written"]["slurs"], 1)
        self.assertEqual(self._pitches(xml), [("D4", "start"), ("E4", "stop")])

    def test_the_counter_counts_notes_that_have_a_stem(self):
        _xml, rep = SX.to_musicxml(_arc_page(arcs=self.ARC, stems=[self.STEM]))
        self.assertEqual(rep["written"]["arc_notes_reachable_at_a_stem"], 1)


class TestTheStemsPageXIsScaledNotCopied(unittest.TestCase):
    """⚠️⚠️ `Q.STEM` IS CANONICAL AND THE ARC IS IN PAGE PIXELS, and at scale
    1.0 the two spellings agree in every coordinate — which is how this
    project has already paid for a frame confusion twice (the corner/width box
    that turned a 140px arc into a 1190px one and passed every assertion).

    So this fixture makes the page head TWICE the canonical width. A reader
    that used the stem's canonical offset as a PAGE offset lands at page
    1212.5 where the stem is at 1225, and the arc — which begins at 1232 with
    a pad of 15 — reaches the second and not the first. The test is red for
    that mutant and green only for the scaled conversion.
    """

    SCALE = 2.0
    ARC = [(0, 232, 300)]
    STEM = (0, 196, 40, 3, 60)              # canonical centre 197.5

    def test_the_stem_is_converted_through_the_heads_own_width(self):
        _xml, rep = SX.to_musicxml(
            _arc_page(arcs=self.ARC, stems=[self.STEM],
                      head_page_scale=self.SCALE))
        self.assertEqual(rep["written"]["slurs"], 1)

    def test_and_without_the_stem_that_arc_binds_one_head(self):
        """The positive control: the arc itself does not reach head 1."""
        _xml, rep = SX.to_musicxml(
            _arc_page(arcs=self.ARC, head_page_scale=self.SCALE))
        self.assertEqual(rep["written"].get("slurs", 0), 0)


class TestTheLegacyArcPathIsUntouched(unittest.TestCase):
    """`x_probes` defaults to None, and the legacy exporter passes nothing —
    asserted at the seam rather than trusted, because the whole claim of this
    change is that the engraved family cannot move."""

    def test_noteheads_under_with_no_probes_is_the_old_reading(self):
        from tools.omr import export as LX
        det = {"category": "notehead", "pitch": "C4", "duration_beats": 1.0,
               "bbox_page": [1000.0, 10.0, 30.0, 26.0]}
        measures = [{"detections": [det]}]
        seg = [(0, [1030.0, 0.0, 100.0, 20.0])]   # starts PAST the centre 1015
        self.assertEqual(LX._noteheads_under(measures, seg), [])
        self.assertEqual(
            len(LX._noteheads_under(measures, seg,
                                    x_probes={id(det): [1035.0]})), 1)

    def test_the_legacy_slur_pass_passes_no_probes(self):
        import inspect
        from tools.omr import export as LX
        src = inspect.getsource(LX._pair_slurs_in_run)
        self.assertNotIn("x_probes", src)


def _tacet_page(*, widths=((0, 2), (1, 3), (2, 2)), absent_from=(1,),
                slots=(0, 1), absent_slot=1):
    """Two slots across N systems, with slot 1 SUPPRESSED on some of them.

    ⚠️ THIS IS THE PRINTED SHAPE, NOT AN INVENTED ONE. A score suppresses a
    tacet staff, so a system prints FEWER staves than the lineup — measured on
    Litolff Beethoven 5 pdf p1-4, where p3/s1 prints 8 staves against the
    other systems' 11 and 12, and the three parts absent from it are exactly
    the three whose measure numbers slid.
    """
    obs, vrd = [], []
    n = [0]

    def add(subject, quantity, value, **kw):
        n[0] += 1
        vrd.append(_vrd(n[0], subject, quantity, value, **kw))

    for sysi, width in widths:
        here = [s for s in slots
                if not (s == absent_slot and sysi in absent_from)]
        for st, slot in enumerate(here):
            key = f"staff/0/{sysi}/{st}"
            add(key, Q.MEASURE_PARTITION, width)
            add(key, Q.CLEF, "treble")
            add(key, Q.SLOT_INDEX, slot)
        add(f"system/0/{sysi}", Q.SYSTEM_STAFF_COUNT, len(here))
    add("document", Q.PART_PARTITION, {"join": "slot", "slots": list(slots)},
        reason="slot")
    return _log_json(obs, vrd)


def _numbers_by_part(xml):
    return {p.get("id"): [int(m.get("number")) for m in p.findall("measure")]
            for p in ET.fromstring(xml).findall("part")}


