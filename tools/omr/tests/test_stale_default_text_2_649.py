"""ROADMAP 2.649 (Probe CO): no comment, docstring, flags-doc row or ROADMAP status may say the opposite of a switch's own code.

THE CONTROLS ARE REAL CASES (CLAUDE.md rule 7). Every stale sentence below is a line that stood on main at e8df2a826 (20
switches, 59 lines, found by Probe CO and by this check run on that tree), copied word for word; every history sentence
is one the probe wrongly counted and this check must leave alone. The check was run on that tree first and FAILED
(59 stale lines); it passes on the corrected tree. A second control plants a stale line in a temporary copy and watches
the check find it, in both directions (OFF said where the code runs ON, ON said where it runs OFF).
"""
import functools
import pathlib
import tempfile
import textwrap
import unittest

from tools.omr.staged import stale_default_text as SD

ROOT = pathlib.Path(__file__).resolve().parents[3]
ON, OFF = "ON", "OFF"


@functools.lru_cache(maxsize=1)
def _states():
    """Every switch's default, found by CALLING its function once for the whole file."""
    return SD.states()


def _fake(**kw):
    return {k: SD.State(k, v) for k, v in kw.items()}


# --- real lines, copied from main e8df2a826 ---------------------------------------------------------------------------
STALE = [
    # (the paragraph as written, the switch, what the code returns)
    ("ROADMAP 2.274 step 1 (flag OMR_PAGE_ARCS, default OFF): the arcs read from the PAGE ink, one run each, across barlines / stems / heads;", "OMR_PAGE_ARCS", ON),
    ("ROADMAP 2.623 round 6 (switch OMR_SLASH_READ_IN_ORDER_BY_INK, built OFF): with it ON the slash is read in Sean's order -- after the head claim", "OMR_SLASH_READ_IN_ORDER_BY_INK", ON),
    ("ROADMAP 2.625 (`OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, built OFF): the other head of an end's second, found along ONE stem's ink", "OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER", ON),
    ("ROADMAP 2.629 (`OMR_STACCATO_DOT_ON_ITS_OWN`, built OFF): `staccato_ink.REASONS`", "OMR_STACCATO_DOT_ON_ITS_OWN", ON),
    ("ROADMAP 2.633 (`OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS`, built OFF, STAGED EXPORT wiring only). THE RULE", "OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS", ON),
    ("ROADMAP 2.402 -- BEAMS ARE READ ONCE ON THE PAGE, FROM THEIR INK (STAGED GATHER reader + the ADJUDICATE join; flag `OMR_BEAMS_READ_ON_THE_PAGE`,\nbuilt OFF, deny-list form: unset = OFF until landed).", "OMR_BEAMS_READ_ON_THE_PAGE", ON),
    ("ROADMAP 2.245 -- a detector box is tested against its OWN class's printed size before it stands as that kind (flag `OMR_BOX_KIND_SIZE`,\ndefault OFF). STAGED ADJUDICATE, PURE", "OMR_BOX_KIND_SIZE", ON),
    # the other direction: the words say ON, the code runs OFF
    ("Flag `OMR_REST_WIDTH_FLOOR`,\ndefault ON since 2026-10-16 (only `0/false/no/off` disables).", "OMR_REST_WIDTH_FLOOR", OFF),
    ("PRODUCER ONLY, default ON (`OMR_VERTICAL_RUNS`). Nothing reads it,\ndeliberately", "OMR_VERTICAL_RUNS", OFF),
    ("Produced by `positions.py` behind `OMR_FAMILY_POSITIONS`, default ON.", "OMR_FAMILY_POSITIONS", OFF),
]

# --- real lines the probe counted and must NOT be findings: history, said in the same sentence -------------------------
HISTORY = [
    ("ROADMAP 2.402 (flag OMR_BEAMS_READ_ON_THE_PAGE, built OFF, now default ON): the beams read ONCE on the page from their INK", "OMR_BEAMS_READ_ON_THE_PAGE", ON),
    ("ROADMAP 2.407 r2 (flag OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK, built OFF, now default ON): a spelled dynamic holds its letters' INK", "OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK", ON),
    ("`gather_ink` (flag `OMR_INK`, **default ON since 2026-09-17** --\nthis comment read `default OFF` until 2026-09-17 evening) is the base ink layer", "OMR_INK", ON),
    ("ROADMAP 2.166 (flag OMR_SYSTEM_ARCS, default ON; erase OMR_SYSTEM_ARCS_ERASE, default OFF): ties/slurs read once per staff", "OMR_SYSTEM_ARCS_ERASE", OFF),
    ("(`OMR_HEAD_TWIN_OF_AN_ACCIDENTAL`, built OFF, now default ON): a sharp, flat or natural is not also a note", "OMR_HEAD_TWIN_OF_AN_ACCIDENTAL", ON),
    ("(built OFF on 12-20, landed ON 12-23)", "OMR_SLASH_READ_IN_ORDER_BY_INK", ON),
]


class TestTheWordsAreReadAgainstTheCode(unittest.TestCase):
    def test_every_real_stale_line_is_a_finding(self):
        for text, flag, code in STALE:
            hits = SD.judge_unit(text, _fake(**{flag: code}))
            self.assertEqual({h[1] for h in hits}, {flag}, f"not found: {text[:80]!r}")

    def test_the_same_lines_pass_when_the_code_agrees(self):
        # the control must be able to PASS as well as fail: flip the code's answer and the same words are fine
        for text, flag, code in STALE:
            other = OFF if code == ON else ON
            self.assertEqual(SD.judge_unit(text, _fake(**{flag: other})), [], f"flagged though the code agrees: {text[:80]!r}")

    def test_history_in_the_same_sentence_is_not_a_finding(self):
        for text, flag, code in HISTORY:
            self.assertEqual(SD.judge_unit(text, _fake(**{flag: code})), [], f"history counted: {text[:80]!r}")

    def test_a_claim_about_a_switch_the_function_cannot_answer_is_not_judged(self):
        unresolved = {"OMR_PARTIAL_BARS": SD.State("OMR_PARTIAL_BARS", "UNRESOLVED", "returns a value")}
        self.assertEqual(SD.judge_unit("flag `OMR_PARTIAL_BARS`, default OFF", unresolved), [])

    def test_the_far_head_comment_names_its_switch_on_the_code_line_below(self):
        # gather.py:2813 at main e8df2a826: a comment block over `FARHEAD_OWNER_ENV = "OMR_FARHEAD_OWNER_LEDGERS"`
        text = "ROADMAP 2.56b's own switch, DEFAULT OFF until Sean has seen the sheet: the far-head note-first look is ALSO run toward each candidate staff."
        hits = SD.judge_unit(text, _fake(OMR_FARHEAD_OWNER_LEDGERS=ON), trail=("OMR_FARHEAD_OWNER_LEDGERS",))
        self.assertEqual([h[1] for h in hits], ["OMR_FARHEAD_OWNER_LEDGERS"])

    def test_a_claim_beside_a_constant_names_the_switch_on_the_next_code_line(self):
        # rhythm.py:3807 at main e8df2a826: the comment names no switch; the constant on the next line does
        text = "ROADMAP 2.173 (Sean 2026-10-19 \"Do both\"): a WHOLE value is decided only for a hollow head no stem touches. DEFAULT OFF until landed."
        hits = SD.judge_unit(text, _fake(OMR_WHOLE_NEEDS_HOLLOW_NO_STEM=ON), trail=("OMR_WHOLE_NEEDS_HOLLOW_NO_STEM",))
        self.assertEqual([h[1] for h in hits], ["OMR_WHOLE_NEEDS_HOLLOW_NO_STEM"])


class TestAPlantedLineInACopyIsFound(unittest.TestCase):
    """The control that can fail, on the real switches and the real resolver."""

    def _scan(self, body, name="planted.py"):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / name
            p.write_text(body)
            return SD.scan_python([p], _states())

    def test_a_planted_off_line_on_a_switch_that_runs_on(self):
        hits = self._scan("# ROADMAP 2.274 step 2 (flag `OMR_PAGE_ARC_WRITE`, default OFF): binds the arcs\nx = 1\n")
        self.assertEqual([(h.flag, h.says, h.code) for h in hits], [("OMR_PAGE_ARC_WRITE", "OFF", "ON")])
        self.assertEqual(hits[0].line, 1)

    def test_a_planted_on_line_in_a_docstring_on_a_switch_that_runs_off(self):
        hits = self._scan('def f():\n    """Flag `OMR_REST_WIDTH_FLOOR`, default ON since 2026-10-16."""\n')
        self.assertEqual([(h.flag, h.says, h.code) for h in hits], [("OMR_REST_WIDTH_FLOOR", "ON", "OFF")])
        self.assertEqual(hits[0].line, 2)

    def test_the_corrected_wording_is_not_found(self):
        self.assertEqual(self._scan("# ROADMAP 2.274 step 2 (flag `OMR_PAGE_ARC_WRITE`, LANDED ON 2026-11-16, default ON): binds the arcs\n"), [])

    def test_a_planted_flags_doc_row(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "flags.md"
            p.write_text("| `OMR_PAGE_ARC_WRITE` | **OFF** (roadmap 2.305) | GATHER |\n| `OMR_REST_WIDTH_FLOOR` | OFF (parked) | x |\n| `OMR_INK` | was ON | x |\n")
            hits = SD.scan_flags_doc(p, _states())
        self.assertEqual([h.flag for h in hits], ["OMR_PAGE_ARC_WRITE"])

    def test_a_planted_roadmap_row_is_settled_by_a_correction_note_not_by_rewriting(self):
        row = "| 2.999 | a lane | built, OFF, NOT merged. Flag `OMR_OWNER_FROM_STAVES` (allow-list, default OFF) until Sean sees the sheet. |\n"
        fixed = row.rstrip(" |\n") + " **CORRECTION 2026-12-24: `OMR_OWNER_FROM_STAVES` is default ON since 2026-10-06.** |\n"
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "ROADMAP.md"
            p.write_text(row)
            self.assertEqual([h.flag for h in SD.scan_roadmap(p, _states())], ["OMR_OWNER_FROM_STAVES"])
            p.write_text(fixed)
            self.assertEqual(SD.scan_roadmap(p, _states()), [])


class TestEachDefaultIsFoundByCallingItsFunction(unittest.TestCase):
    """The resolver, on switches whose answer is known from the page-facts and the flags doc."""

    @classmethod
    def setUpClass(cls):
        cls.st = _states()

    def test_known_on_and_off(self):
        for flag, want in (("OMR_STROKE_OWNER", ON),                      # read through an aliased module constant (`SO.ENV`)
                           ("OMR_PAGE_ARC_WRITE", ON), ("OMR_BEAMS_READ_ON_THE_PAGE", ON),
                           ("OMR_REST_WIDTH_FLOOR", OFF), ("OMR_VERTICAL_RUNS", OFF), ("OMR_FAMILY_POSITIONS", OFF)):
            self.assertEqual(self.st[flag].state, want, flag)

    def test_a_switch_the_other_switch_turns_on_is_on_in_effect(self):
        # `OMR_PAGE_ARCS`' own default is "0"; `OMR_PAGE_ARC_WRITE` (default ON) turns the reader on. Same for the kept readings.
        self.assertEqual(self.st["OMR_PAGE_ARCS"].state, ON)
        self.assertEqual(self.st["OMR_KEEP_REFUSED_WORD_READINGS"].state, ON)

    def test_a_helper_that_takes_the_name_is_called_with_it(self):
        self.assertEqual(self.st["OMR_ARC_CLOSEST_HEAD"].state, OFF)      # arc_claim._on("OMR_ARC_CLOSEST_HEAD")
        self.assertIn(self.st["OMR_NO_LONE_A"].state, (ON, OFF))

    def test_what_cannot_be_called_is_listed_and_counted_never_skipped(self):
        findings, unresolved, resolved = SD.check(self.st)
        self.assertGreater(resolved, 300)
        self.assertEqual(resolved + len(unresolved), len(self.st))
        names = {s.flag for s in unresolved}
        self.assertIn("OMR_PARTIAL_BARS", names)                          # returns "on" / "narrowed" ...: a value, not a yes/no
        self.assertIn("OMR_DETECTOR_VIEWS_PHASES", names)                 # returns a number
        for s in unresolved:
            self.assertTrue(s.why, f"{s.flag} is unresolved with no reason")

    def test_every_switch_read_in_staged_is_in_the_table(self):
        reads = {r.flag for r in SD.find_reads()}
        self.assertEqual(reads - set(self.st), set())


class TestTheTreeSaysWhatTheCodeDoes(unittest.TestCase):
    def test_no_stale_default_text(self):
        findings, unresolved, resolved = SD.check(_states())
        self.assertEqual([f.render() for f in findings], [],
                         "a comment, docstring, flags-doc row or ROADMAP status says the opposite of its switch's code: say what the code does "
                         "('LANDED ON <date>, default ON' / 'default OFF'), or, for a true history line the same-sentence rule cannot tell, "
                         "name it in `stale_default_text.ALLOW` with its reason")


if __name__ == "__main__":
    unittest.main()
