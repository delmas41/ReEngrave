"""ROADMAP 2.751 -- the sign before each note of a chord, read at that note's own height with the staff lines left in
(switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, default ON 2027-01-01): GATHER `sign_at_notes_height.measure_page`, ADJUDICATE
`adjudicate_sign_at_notes_height` over `read_notes`, EVALUATE `narrow_sign_at_notes_height`, INFER `choose_sign_at_notes_height`, EXPORT
`sign_at_notes_height_guess_of`.

Every pixel case is a named bar of the two plates (`data_sign_at_notes_height_2_751.npz`: the page's raw ink and its staff-line ink round the chord, the
heads as GATHER places them, the stems as the page reads them); nothing is drawn. `says` tells whose word the answer is: Sean's bar truth, or
our own look at the print on pages he has not answered. Two pages (Brahms p5, Litolff p2) carry the ink of the single signs that teach
the page's own shapes; the others carry the shapes that page taught."""
import copy
import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import adjudicate as A
from tools.omr.staged import consequences as C
from tools.omr.staged import evaluate as E
from tools.omr.staged import export as X
from tools.omr.staged import infer as I
from tools.omr.staged import inferences as INF
from tools.omr.staged import sign_at_notes_height as S
from tools.omr.staged.record import Candidate, Kind, Log, Outcome, Q, READERS, Subject, Verdict

_Z = np.load(pathlib.Path(__file__).parent / "data_sign_at_notes_height_2_751.npz")
META = json.loads(str(_Z["meta"]))
CASES = {c["name"]: c for c in META["cases"]}
_ROWS = {}


def _page(pg):
    m = META["pages"][pg]
    h, w = m["shape"]
    bits = lambda k: np.unpackbits(_Z[pg + k])[: h * w].reshape(h, w).astype(bool)          # noqa: E731
    return bits("_ink"), bits("_staff"), copy.deepcopy(m["heads"]), [tuple(s) for s in m["signs"]], [tuple(v) for v in m["limits"]], m["barred"]


def _measure(pg, ink=None, staff=None, barred=None, limits=None):
    i, s, heads, signs, lim, bar = _page(pg)
    m = META["pages"][pg]
    ctx = mock.patch.object(S, "learn", lambda _e: m["shapes"]) if m["examples"] is None else mock.patch.object(S, "ENV", S.ENV)
    with ctx:
        return S.measure_page(i if ink is None else ink, s if staff is None else staff, heads, signs, lim if limits is None else limits,
                              bar if barred is None else barred)


def rows_of(pg):
    if pg not in _ROWS:
        _ROWS[pg] = _measure(pg)
    return _ROWS[pg]


def read(c, rows=None, one_stem=False):
    rows = rows if rows is not None else rows_of(c["page"])[0]
    if c["mark"] not in rows:
        return None
    notes = [dict(key=k, row=rows[k], place=c["places"][k], stem=one_stem or k in c["stem"]) for k in c["stem"] + c["near"] if k in rows]
    return S.read_notes(notes, c["not_notes"]).get(c["mark"])


def kind(name, **kw):
    got = read(CASES[name], **kw)
    return got and got["kind"]


class TestSwitch(unittest.TestCase):
    def test_unset_is_on_and_zero_gives_the_old_behaviour(self):
        for val, want in ((None, True), ("0", False), ("false", False), ("no", False), ("off", False), ("1", True), ("on", True)):
            e = {k: v for k, v in os.environ.items() if k != S.ENV}
            if val is not None:
                e[S.ENV] = val
            with mock.patch.dict(os.environ, e, clear=True):
                self.assertEqual(S.enabled(), want, val)
                self.assertEqual(I.SIGN_AT_NOTES_HEIGHT_SWITCH(), want, val)


class TestTheSignLevelWithTheNote(unittest.TestCase):
    #: a sign printed before a chord note, lost today: each must be read, on that note
    READS = {"Litolff Clarinet 149": "sharp", "Litolff Clarinet 155": "sharp", "Litolff Bassoon 170": "natural", "Litolff Violin 168": "sharp",
             "Litolff Violin 170": "natural", "Litolff Clarinet 302": "sharp", "Litolff Viola 54": "flat", "Litolff Bassoon 81": "flat",
             "Brahms Viola 263": "natural", "Brahms Oboe 274": "flat", "Brahms Viola 276": "sharp", "Brahms Oboe 365": "natural",
             "Brahms Oboe 366 A": "natural", "Brahms Oboe 366 E": "natural", "Brahms Bassoon 362": "flat", "Brahms Violin 363": "flat",
             "Brahms Bassoon 84": "natural"}

    def test_each_lost_sign_is_read_on_its_note(self):
        for name, want in self.READS.items():
            self.assertEqual(CASES[name]["says"], "sean", name)
            self.assertEqual(kind(name), want, name)

    def test_no_upright_serves_two_notes(self):
        for name in self.READS:
            c = CASES[name]
            ats = []
            for k in c["stem"]:
                got = read(dict(c, mark=k))
                if got and got["at"]:
                    ats.append((k, [x for x in got["at"] if x is not None]))
            for i, (a, xa) in enumerate(ats):
                for b, xb in ats[i + 1:]:
                    self.assertFalse(set(xa) & set(xb), (name, a, b))

    def test_the_wrong_height_does_not_read_it(self):
        """THE CONTROL THAT CAN FAIL: three staff spaces away the same ink gives no sign of that kind to the note."""
        wrong = 0
        for name, want in self.READS.items():
            c = copy.deepcopy(CASES[name])
            rows = copy.deepcopy(rows_of(c["page"])[0])
            row = rows[c["mark"]]
            row["fits"] = {str(row["place"] + d): v for d, v in ((6, {}), (7, {}))}
            wrong += read(c, rows=rows)["kind"] == want
        self.assertEqual(wrong, 0)

    def test_with_the_ink_of_the_sign_rubbed_out_nothing_is_read(self):
        for name in ("Litolff Violin 170", "Brahms Viola 263", "Brahms Oboe 274"):
            c = CASES[name]
            ink, staff, *_ = _page(c["page"])
            row = rows_of(c["page"])[0][c["mark"]]
            y, sp, left = row["top"] + c["places"][c["mark"]] * row["space"] / 2, row["space"], row["left"]
            ink[int(y - 3 * sp): int(y + 3 * sp), int(left - 3.2 * sp): int(left)] = False
            self.assertIsNone(kind(name, rows=_measure(c["page"], ink=ink)[0]), name)


class TestItSaysWhereItCannotTell(unittest.TestCase):
    def test_the_four_it_cannot_read_are_silent_never_wrong(self):
        for name in CASES:
            if name.startswith("silent:"):
                self.assertIsNone(kind(name), name)

    def test_a_sign_seen_and_not_told_apart_carries_what_it_could_be(self):
        got = read(CASES["silent: Brahms Violin 362"])
        self.assertEqual(set(got["seen"]), {"flat", "natural"})                # he prints a flat: it is among them


class TestNevers(unittest.TestCase):
    def test_two_notes_on_two_stems_are_no_chord(self):
        """Litolff Oboe 268, small cadenza notes: Probe EH's one invention."""
        self.assertIsNone(read(CASES["separate stems: Litolff Oboe 268 F"]))
        c = CASES["Brahms Oboe 366 E"]                                        # a real chord read as if its notes shared no stem
        self.assertIsNone(read(dict(c, stem=[c["mark"]], near=[k for k in c["stem"] + c["near"] if k != c["mark"]])))

    def test_a_natural_is_not_a_sharp(self):
        self.assertEqual(kind("natural not a sharp: Brahms p18"), "natural")

    def test_an_eighth_rest_is_not_a_flat(self):
        self.assertIsNone(kind("rest not a flat: Brahms p13"))

    def test_the_letters_ff_are_not_a_sharp_and_would_be_without_the_guard(self):
        names = [n for n in CASES if n.startswith("letters ff")]
        self.assertEqual(len(names), 2)
        bare = _measure("bra3", barred=[])[0]
        for n in names:
            self.assertIsNone(kind(n), n)
        self.assertIn("sharp", [kind(n, rows=bare) for n in names])

    def test_a_broken_natural_is_not_a_flat_and_would_be_without_the_guard(self):
        n = "broken natural not a flat: Litolff p6"
        self.assertIsNone(kind(n))
        with mock.patch.object(S, "UPPER_INK_MAX", 9.0):
            self.assertEqual(kind(n, rows=_measure("lit6")[0]), "flat")

    def test_a_key_signature_flat_is_not_the_notes(self):
        self.assertIsNone(kind("key flat not a note flat: Litolff p2"))

    def test_a_sign_at_the_neighbours_height_is_the_neighbours(self):
        for n in [n for n in CASES if n.startswith("neighbour height")]:
            self.assertIsNone(kind(n), n)
        self.assertEqual(kind("its own natural: Brahms Viola 281"), "natural")


class TestThePageTeachesItsOwnShapes(unittest.TestCase):
    def test_learned_from_the_pages_own_named_signs(self):
        for pg, m in META["pages"].items():
            if m["examples"] is None:
                continue
            _rows, census = rows_of(pg)
            self.assertEqual(census["examples"], m["examples"])
            for k, n in m["examples"].items():
                if n < S.EXAMPLES_MIN:
                    self.assertEqual(census["shapes"][k]["examples"], 0, (pg, k))
        self.assertGreaterEqual(rows_of("bra5")[1]["shapes"]["flat"]["examples"], S.EXAMPLES_MIN)          # Brahms p5's own flats

    def test_a_page_whose_signs_differ_keeps_the_starting_shape(self):
        """Litolff p2's ten naturals (broken strokes) differ too much to be a guide."""
        shape = rows_of("lit2")[1]["shapes"]["natural"]
        self.assertEqual((shape["examples"], tuple(shape["left"])), (0, S.START["natural"]["L"]))
        self.assertEqual(S.learn([])["flat"], S.starting_shapes()["flat"])

    def test_of_two_key_readings_the_narrower_stands(self):
        self.assertEqual(S.key_areas([[773, 0, 968, 9], [773, 0, 893, 9]]), [[773, 0, 893, 9]])


# ───────────── the stages, on one real chord (Brahms Viola 263) ─────────────

def _log(name, tie=None, family=None, before=False, spelled="natural", later=()):
    """A record holding one real chord's rows; `tie`: a boxed sign tied to the note, with its strokes' `family` and box reach."""
    c = CASES[name]
    log = Log()
    rows = rows_of(c["page"])[0]
    keys = [k for k in c["stem"] + c["near"] if k in rows]
    heads = {h["key"]: h for h in META["pages"][c["page"]]["heads"]}
    for k in keys:
        s = Subject.from_key(k)
        b = heads[k]["box"]
        log.observe(s, Q.GLYPH_BOX, ["noteheadBlack", b[0], b[1], b[2], b[3]], reader=READERS.DETECTOR, frame="page", bbox_page_px=b)
        log.observe(s, Q.SIGN_AT_NOTES_HEIGHT_INK, 1, reader=READERS.INK_SHAPE_LAYER, frame="page", **json.loads(json.dumps(rows[k])))
        log.observe(s, Q.NOTE_STEM_AT, "up", reader=READERS.CV_STROKE, frame="page", joins=[{"stem": 1 if k in c["stem"] else 2}])
    if tie:
        g = Subject.from_key("/".join(c["mark"].split("/")[:-1]) + "/99")
        log.observe(g, Q.GLYPH_BOX, ["accidentalSharp"] + list(tie), reader=READERS.DETECTOR, frame="page", bbox_page_px=list(tie))
        log.freeze()
        _v(log, g, Q.ACCIDENTAL_OWNER, c["mark"], detail={"alteration": "#", "family": family or {}})
    else:
        log.freeze()
    for k in keys:
        _v(log, Subject.from_key(k), Q.NOTEHEAD_POSITION, c["places"][k])
        _v(log, Subject.from_key(k), Q.PITCH, c["his"][0] + c["his"][-1] if k == c["mark"] else "C1")
    for k in c["not_notes"]:                                                  # the boxes the record refused as notes (Brahms Violin 363 has one before the chord)
        _v(log, Subject.from_key(k), Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, True)
    if before:
        _v(log, Subject.from_key(c["mark"]), Q.SIGN_BEFORE_NOTE, "#")
    if spelled is not None:
        _v(log, Subject.from_key(c["mark"]), Q.ACCIDENTAL, spelled)
    return log, c


def _v(log, sub, q, value, detail=None):
    return log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=q, outcome=Outcome.DECIDED, value=value, decider="test", reason="test",
                              considered=(), basis=(), detail=detail or {}))


def _run(log, c):
    with mock.patch.dict(os.environ, {S.ENV: "1"}):
        A.run(log, order=(Q.SIGN_AT_NOTES_HEIGHT,))
    sub = Subject.from_key(c["mark"])
    return log.verdict(Q.SIGN_AT_NOTES_HEIGHT, sub), sub


class TestTheStages(unittest.TestCase):
    NAME = "Brahms Viola 263"

    def test_off_nothing_is_filed(self):
        log, c = _log(self.NAME)
        with mock.patch.dict(os.environ, {S.ENV: "0"}):
            A.run(log, order=(Q.SIGN_AT_NOTES_HEIGHT,))
        self.assertIsNone(log.verdict(Q.SIGN_AT_NOTES_HEIGHT, Subject.from_key(c["mark"])))

    def test_narrowed_opened_chosen_and_written_blue_never_plain(self):
        log, c = _log(self.NAME, spelled="#")
        v, sub = _run(log, c)
        self.assertEqual((v.outcome, v.reason), (Outcome.NARROWED, "sign_level_with_this_note"))
        got = C.narrow_sign_at_notes_height(log, sub, v)
        self.assertEqual([(g.subject.to_key(), g.outcome, g.candidates[0].value, g.candidates[1].value) for g in got],
                         [(c["mark"], Outcome.NARROWED, "natural", "#")])
        rec = X.Record({"record": json.loads(json.dumps(log.to_json(), default=str))})
        with self.assertRaises(RuntimeError):
            X.sign_at_notes_height_guess_of(rec, c["mark"])                    # EXPORT never picks from an open one
        props = INF.choose_sign_at_notes_height(log, sub.at(Kind.STAFF))
        self.assertEqual([(p.subject.to_key(), p.value) for p in props], [(c["mark"], "natural")])

    def test_no_reading_is_ever_decided(self):
        """The cut-offs were tuned on two plates ([4.7]): `Q.SIGN_AT_NOTES_HEIGHT` narrows or abstains and is never Outcome.DECIDED."""
        for name in TestTheSignLevelWithTheNote.READS:
            log, c = _log(name, spelled="##")
            v, _sub = _run(log, c)
            self.assertEqual((v.outcome, v.value, v.quantity), (Outcome.NARROWED, None, Q.SIGN_AT_NOTES_HEIGHT), name)
            self.assertFalse([w for w in log.verdicts(Q.SIGN_AT_NOTES_HEIGHT, Subject.from_key(c["mark"])) if w.outcome is Outcome.DECIDED], name)

    def test_where_the_spelling_agrees_nothing_opens(self):
        log, c = _log(self.NAME, spelled="natural")
        v, sub = _run(log, c)
        self.assertEqual(C.narrow_sign_at_notes_height(log, sub, v), [])

    def test_a_key_infer_filled_never_writes_its_flat_plain_over_the_sign(self):
        """Litolff p10, Bassoon (the same thing on Violin 170's pixels): the staff's key was not read, INFER filled it, and only the bounded second
        EVALUATE spelled the note with the key's flat -- after this rule's one turn. The rule is asked again there, and INFER chooses."""
        from tools.omr.staged import evaluate as EV, infer as IN
        log, c = _log("Litolff Violin 170", spelled=None)
        with mock.patch.dict(os.environ, {S.ENV: "1"}):
            A.run(log, order=(Q.SIGN_AT_NOTES_HEIGHT,))
            EV.run(log)
            sub = Subject.from_key(c["mark"])
            self.assertIsNone(log.verdict(Q.ACCIDENTAL, sub))                    # no key yet: the letter is natural as it stands
            key = log.record(Verdict(id=log._next_id("vrd"), subject=sub.at(Kind.STAFF), quantity=Q.KEY_SIGNATURE, outcome=Outcome.DECIDED, value=-3,
                                     decider="infer:fill_part_key", reason="test", considered=(), basis=(), detail={"inferred": True}))
            n = len(log.all_verdicts())
            EV.run_over(log, [key])
            filed = log.all_verdicts()[n:]
            self.assertEqual([(v.decider, v.outcome) for v in filed if v.subject == sub and v.quantity == Q.ACCIDENTAL],
                             [("respell_accidental", Outcome.DECIDED), ("narrow_sign_at_notes_height", Outcome.NARROWED)])
            IN.choose_after_bounded_evaluate(log, filed, None)
            got = log.verdict(Q.ACCIDENTAL, sub)
            self.assertEqual((got.value, got.decider), ("natural", "infer:choose_sign_at_notes_height"))
            EV.run_over(log, [key])                                             # and what INFER chose is not opened again
            self.assertEqual(log.verdict(Q.ACCIDENTAL, sub).id, got.id)

    def test_over_a_shared_box_only(self):
        c = CASES[self.NAME]
        row = rows_of(c["page"])[0][c["mark"]]
        y, sp, left = row["top"] + c["places"][c["mark"]] * row["space"] / 2, row["space"], row["left"]
        alone = [left - 2 * sp, y - .4 * sp, left, y + .4 * sp]
        whole = [left - 2 * sp, y - 4 * sp, left, y + 4 * sp]
        for box, family, before, want in ((whole, {"type": "unclear"}, False, "sign_level_with_this_note"),
                                          (alone, {"type": "unclear", "why": "more_than_two_stems"}, False, "sign_level_with_this_note"),
                                          (alone, {"type": "unclear"}, False, "its_boxed_sign_is_shared_with_no_other_note"),
                                          (whole, {"type": "sharp"}, False, "its_sign_is_read_from_its_own_ink"),
                                          (None, None, True, "its_sign_is_read_from_its_own_ink")):
            log, c = _log(self.NAME, tie=box, family=family, before=before)
            self.assertEqual(_run(log, c)[0].reason, want, (box, family, before))

    def test_seen_and_not_told_apart_is_blue_and_moves_nothing(self):
        log, c = _log("silent: Brahms Violin 362", spelled="natural")
        v, sub = _run(log, c)
        self.assertEqual((v.outcome, v.reason), (Outcome.NARROWED, "signs_level_with_it_not_told_apart"))
        self.assertEqual(C.narrow_sign_at_notes_height(log, sub, v), [])
        g = X.sign_at_notes_height_guess_of(X.Record({"record": json.loads(json.dumps(log.to_json(), default=str))}), c["mark"])
        self.assertEqual([x["value"] for x in g["candidates"]], ["C5", "Cb5"])
        self.assertEqual(g["chosen"]["value"], "C5")

    def test_it_runs_after_every_other_sign(self):
        o = list(A.ORDER)
        for q in (Q.ACCIDENTAL_OWNER, Q.SIGN_BEFORE_NOTE, Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE):
            self.assertLess(o.index(q), o.index(Q.SIGN_AT_NOTES_HEIGHT), q)
        E._ensure_rules()
        names = [r.consequence.value for r in E.execution_order()]
        for n in ("apply_printed_accidental", "apply_sign_read_before_its_note"):
            self.assertLess(names.index(n), names.index("narrow_sign_at_notes_height"), n)


if __name__ == "__main__":
    unittest.main()
