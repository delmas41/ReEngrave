"""ROADMAP 2.690 rule 1 -- a boxed sign two readings of its ink name differently is not decided by one of them
(switch `OMR_SIGN_TWO_READINGS`, built OFF: EVALUATE `narrow_sign_two_readings`, INFER `choose_sign_two_readings`, EXPORT
`sign_two_readings_guess_of`) -- and rule 2 -- a flat's bowl is small (switch `OMR_FLAT_BOWL_TOO_TALL`, built OFF: EVALUATE
`narrow_flat_bowl_too_tall`, INFER `choose_flat_bowl_too_tall`, the same EXPORT reader) -- and rule 3 -- a sharp's uprights are tall
(switch `OMR_SHARP_UPRIGHTS_TOO_SHORT`, built OFF: EVALUATE `narrow_sharp_uprights_too_short`, INFER `choose_sharp_uprights_too_short`).

The cases are REAL saved rows (`data_sign_two_readings_2_690.json`): for each note Sean has answered, the detail of the DECIDED owner
verdict of the one boxed sign tied to it and the note's own `sign_before_note` verdict, with his spelling. Three are the rule's reads; the
others are the notes it must leave alone, chosen so that each condition of the rule has a real note that would go wrong without it."""

import copy
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import evaluate as E
from tools.omr.staged import export as X
from tools.omr.staged import infer as I
from tools.omr.staged import sign_two_readings as ST
from tools.omr.staged.record import Q

DATA = json.loads((pathlib.Path(__file__).parent / "data_sign_two_readings_2_690.json").read_text())
CASES = DATA["cases"]


def _read(c):
    s = c["sign_before_note"] or {}
    aside = s.get("detail") if (s.get("outcome") == "abstained" and s.get("reason") == ST.SET_ASIDE_REASON) else None
    return ST.other_reading(c["owner_detail"], aside)


def _name(c):
    return "%s p%s %s bar %s (his %s)" % (c["plate"], c["page"], c["instrument"], c["bar"], c["his"])


class TestSwitchIsOnByDefault(unittest.TestCase):
    def test_on_unset_empty_and_typos_off_only_by_the_deny_list(self):
        """Landing run 11 (2026-12-27): ON by default; only 0/false/no/off turn it off."""
        for val in (None, "", "1", "yess", "ON!"):
            e = {k: v for k, v in os.environ.items() if k != ST.ENV}
            if val is not None:
                e[ST.ENV] = val
            with mock.patch.dict(os.environ, e, clear=True):
                self.assertTrue(ST.enabled(), val)
                self.assertTrue(I.SIGN_TWO_READINGS_SWITCH(), val)
        for val in ("0", "false", "no", "off"):
            with mock.patch.dict(os.environ, {ST.ENV: val}):
                self.assertFalse(ST.enabled(), val)
                self.assertFalse(I.SIGN_TWO_READINGS_SWITCH(), val)


class TestOnHisAnsweredNotes(unittest.TestCase):
    def test_the_fixture_holds_both_publishers_reads_and_controls(self):
        groups = {(c["plate"], c["group"].split(":")[0]) for c in CASES}
        for plate in ("litolff-fullsize", "brahms"):
            self.assertIn((plate, "reads"), groups)
            self.assertIn((plate, "silent"), groups)

    def test_every_read_shows_his_sign_first_and_keeps_the_strokes_second(self):
        reads = [c for c in CASES if c["group"] == "reads"]
        self.assertEqual(sorted((c["instrument"], c["bar"]) for c in reads), [("Clarinet", "69"), ("Violin", "101"), ("Violin", "168")])
        for c in reads:
            got = _read(c)
            self.assertIsNotNone(got, _name(c))
            self.assertEqual(got["others"], c["his_alteration"], _name(c))
            self.assertEqual(got["strokes"], c["owner_detail"]["alteration"], _name(c))
            self.assertNotEqual(got["strokes"], got["others"], _name(c))

    def test_every_other_note_is_left_alone(self):
        silent = [c for c in CASES if c["group"] != "reads"]
        self.assertGreaterEqual(len(silent), 10)
        for c in silent:
            self.assertIsNone(_read(c), _name(c))

    def test_the_class_alone_changes_nothing(self):
        """The detector's class names another sign and the whole shape does not: on his notes the strokes are right there far more often than
        not (Litolff Cello & Bass 18, Brahms Flute 62), so the class may never be enough -- and where it would have been right (Bassoons 49,
        52) the note stays as it is, counted as left."""
        names = {(c["instrument"], c["bar"]): c for c in CASES}
        for k in (("Cello & Bass", "18"), ("Flute", "62"), ("Bassoons", "49"), ("Bassoons", "52"), ("Bassoon", "84")):
            self.assertIsNone(_read(names[k]), k)

    def test_without_the_class_two_right_notes_would_be_turned(self):
        """THE CONTROL THAT FAILS WITHOUT THE CONDITION: Litolff Violin 292 and Brahms Oboe 68 -- the whole shape reads another sign, the class
        sides with the strokes, and the strokes are RIGHT. With the class made to agree with the whole shape the rule would fire and show a
        sign that is not his first."""
        for c in CASES:
            if not c["group"].startswith("silent: the whole shape reads another sign"):
                continue
            self.assertEqual(c["strokes"], "strokes right", _name(c))
            self.assertIsNone(_read(c), _name(c))
            bent = copy.deepcopy(c)
            ink = bent["sign_before_note"]["detail"]["the_ink_read"]
            bent["owner_detail"]["family"]["detector_type"] = ink
            got = _read(bent)
            self.assertIsNotNone(got, _name(c))
            self.assertNotEqual(got["others"], c["his_alteration"], _name(c))

    def test_never_where_the_whole_shape_still_allows_the_strokes_sign(self):
        c = copy.deepcopy(next(c for c in CASES if c["instrument"] == "Clarinet" and c["bar"] == "69"))
        self.assertIsNotNone(_read(c))
        c["sign_before_note"]["detail"]["candidates"] = ["sharp", "natural"]
        self.assertIsNone(_read(c))

    def test_never_where_the_strokes_named_no_kind_or_another_sign_was_set_aside(self):
        c = copy.deepcopy(next(c for c in CASES if c["instrument"] == "Violin" and c["bar"] == "101"))
        d = copy.deepcopy(c)
        d["owner_detail"]["family"]["type"] = "unclear"
        self.assertIsNone(_read(d))
        d = copy.deepcopy(c)
        d["sign_before_note"]["detail"]["written"] = "#"
        self.assertIsNone(_read(d))
        d = copy.deepcopy(c)
        d["sign_before_note"]["reason"] = "page_lacks_a_sign_shape"
        self.assertIsNone(_read(d))
        self.assertIsNone(ST.other_reading(None, None))


class TestItRunsAfterEverySign(unittest.TestCase):
    def test_order(self):
        E._ensure_rules()
        order = [r.consequence.value for r in E.execution_order()]
        i = order.index("narrow_sign_two_readings")
        self.assertGreater(i, order.index("apply_printed_accidental"))
        self.assertGreater(i, order.index("apply_sign_read_before_its_note"))
        self.assertGreater(i, order.index("move_glyph"))
        self.assertLess(i, order.index("narrow_by_another_staffs_sign"))

    def test_it_is_called_on_the_reading_that_was_set_aside(self):
        E._ensure_rules()
        r = next(r for r in E.RULES if r.consequence.value == "narrow_sign_two_readings")
        self.assertTrue(r.fires_unsettled)
        self.assertEqual((r.cause, r.effect), (Q.SIGN_BEFORE_NOTE, Q.ACCIDENTAL))


BOWLS = DATA["bowl_cases"]


class TestRule2AFlatsBowlIsSmall(unittest.TestCase):
    """`OMR_FLAT_BOWL_TOO_TALL` (built OFF): EVALUATE `narrow_flat_bowl_too_tall`, INFER `choose_flat_bowl_too_tall`."""

    def test_the_switch_is_on_by_default_and_is_its_own(self):
        """Landing run 11 (2026-12-27): ON by default (deny-list), and it turns on nothing but itself."""
        base = {k: v for k, v in os.environ.items() if k not in (ST.ENV, ST.TALL_ENV)}
        for val in (None, "", "1", "yess"):
            e = dict(base, **{ST.ENV: "0"})
            if val is not None:
                e[ST.TALL_ENV] = val
            with mock.patch.dict(os.environ, e, clear=True):
                self.assertTrue(ST.tall_bowl_enabled() and I.FLAT_BOWL_TOO_TALL_SWITCH(), val)
                self.assertFalse(ST.enabled(), val)
        for val in ("0", "off", "no", "false"):
            with mock.patch.dict(os.environ, dict(base, **{ST.TALL_ENV: val, ST.ENV: "1"}), clear=True):
                self.assertFalse(ST.tall_bowl_enabled() or I.FLAT_BOWL_TOO_TALL_SWITCH(), val)

    def test_every_flat_of_his_is_left_alone_on_both_publishers(self):
        right = [c for c in BOWLS if c["strokes"] == "strokes right"]
        self.assertEqual({c["plate"] for c in right}, {"litolff-fullsize", "brahms"})
        for c in right:
            self.assertEqual(c["his_alteration"], "b", _name(c))
            self.assertLess(c["bowl_h_sp"], ST.FLAT_BOWL_MAX_SP, _name(c))
            self.assertIsNone(ST.flat_bowl_too_tall(c["owner_detail"]), _name(c))

    def test_the_four_naturals_read_as_flats_show_the_natural_first(self):
        reads = [c for c in BOWLS if c["n_tied"] == 1 and ST.flat_bowl_too_tall(c["owner_detail"])]
        self.assertEqual(sorted((c["instrument"], c["bar"]) for c in reads), [("Oboe", "170"), ("Oboe", "300"), ("Violin", "101"), ("Violin", "168")])
        for c in reads:
            got = ST.flat_bowl_too_tall(c["owner_detail"])
            self.assertEqual((got["strokes"], got["others"]), ("b", c["his_alteration"]), _name(c))
            self.assertGreaterEqual(got["bowl_h_sp"], ST.FLAT_BOWL_MAX_SP)

    def test_the_bowl_alone_is_what_separates_them(self):
        """THE CONTROL THAT FAILS WITHOUT THE CONDITION: his tallest right flats (Litolff Violin 92, Brahms Bassoon 11) with the detector made to
        name a natural are still left alone -- and with a read's bowl made a flat's size the read falls silent."""
        for c in BOWLS:
            if c["strokes"] != "strokes right":
                continue
            bent = copy.deepcopy(c["owner_detail"])
            bent["family"]["detector_type"] = "natural"
            self.assertIsNone(ST.flat_bowl_too_tall(bent), _name(c))
        c = next(c for c in BOWLS if c["instrument"] == "Oboe" and c["bar"] == "170")
        bent = copy.deepcopy(c["owner_detail"])
        bent["family"]["features"]["bowl_h_sp"] = 1.25
        self.assertIsNone(ST.flat_bowl_too_tall(bent))

    def test_never_where_the_detector_names_a_flat_or_nothing(self):
        c = next(c for c in BOWLS if c["instrument"] == "Violin" and c["bar"] == "101")
        for cls in ("flat", None, "unclear"):
            bent = copy.deepcopy(c["owner_detail"])
            bent["family"]["detector_type"] = cls
            self.assertIsNone(ST.flat_bowl_too_tall(bent), cls)
        # Brahms Cello bar 9 (his B natural): the detector named nothing and the bowl is just over his tallest flat's -- left, and counted
        cello = next(c for c in BOWLS if c["plate"] == "brahms" and c["strokes"] == "strokes wrong")
        self.assertIsNone(ST.flat_bowl_too_tall(cello["owner_detail"]))

    def test_two_boxed_signs_on_one_note_are_not_this_rules(self):
        """Litolff Clarinet bar 155 (his G sharp): TWO boxed signs are tied to the note; the arithmetic alone would name a natural, which is
        not his -- the rule in EVALUATE never acts where two boxed signs are tied (the reader is told how many), and this real note is why."""
        c = next(c for c in BOWLS if c["instrument"] == "Clarinet" and c["bar"] == "155")
        self.assertEqual(c["n_tied"], 2)
        self.assertIsNone(ST.flat_bowl_too_tall(c["owner_detail"], signs_on_the_note=c["n_tied"]))
        # THE CONTROL THAT FAILS WITHOUT THE CONDITION: asked as if it were the only sign, the rule would name a natural -- not his sharp
        self.assertNotEqual(ST.flat_bowl_too_tall(c["owner_detail"], signs_on_the_note=1)["others"], c["his_alteration"])
        for r in (x for x in BOWLS if x["n_tied"] == 1 and x["strokes"] == "strokes wrong" and x["plate"] == "litolff-fullsize"):
            self.assertIsNone(ST.flat_bowl_too_tall(r["owner_detail"], signs_on_the_note=2), _name(r))

    def test_it_runs_after_the_boxed_signs_own_rule(self):
        E._ensure_rules()
        order = [r.consequence.value for r in E.execution_order()]
        i = order.index("narrow_flat_bowl_too_tall")
        self.assertGreater(i, order.index("apply_printed_accidental"))
        self.assertLess(i, order.index("narrow_by_another_staffs_sign"))

    def test_the_file_never_takes_this_narrowing_either(self):
        v = {"outcome": "narrowed", "decider": ST.TALL_DECIDER, "reason": ST.TALL_REASON_OPEN, "value": None}
        with self.assertRaises(RuntimeError):
            X.sign_two_readings_guess_of(_Rec(v), "glyph/5/1/1/12/2")
        v = {"outcome": "decided", "decider": X.FLAT_BOWL_TOO_TALL_INFER_DECIDER, "value": "natural",
             "detail": {"strokes_alteration": "b", "accidental_glyph": "glyph/5/1/1/12/0"}}
        g = X.sign_two_readings_guess_of(_Rec(v), "glyph/5/1/1/12/2")
        self.assertEqual((g["rule"], len(g["candidates"])), ("choose_flat_bowl_too_tall", 2))
        self.assertEqual(g["chosen"]["value"], g["candidates"][0]["value"])


UPRIGHTS = DATA["upright_cases"]


class TestRule3ASharpsUprightsAreTall(unittest.TestCase):
    """`OMR_SHARP_UPRIGHTS_TOO_SHORT` (built OFF): EVALUATE `narrow_sharp_uprights_too_short`, INFER `choose_sharp_uprights_too_short`."""

    def test_the_switch_is_on_by_default_and_is_its_own(self):
        """Landing run 11 (2026-12-27): ON by default (deny-list), and it turns on nothing but itself."""
        base = {k: v for k, v in os.environ.items() if k not in (ST.ENV, ST.TALL_ENV, ST.SHORT_ENV)}
        for val in (None, "", "1", "yess"):
            e = dict(base, **{ST.ENV: "0", ST.TALL_ENV: "0"})
            if val is not None:
                e[ST.SHORT_ENV] = val
            with mock.patch.dict(os.environ, e, clear=True):
                self.assertTrue(ST.short_uprights_enabled() and I.SHARP_UPRIGHTS_TOO_SHORT_SWITCH(), val)
                self.assertFalse(ST.enabled() or ST.tall_bowl_enabled(), val)
        for val in ("0", "off", "no", "false"):
            with mock.patch.dict(os.environ, {**base, ST.SHORT_ENV: val, ST.ENV: "1", ST.TALL_ENV: "1"}, clear=True):
                self.assertFalse(ST.short_uprights_enabled() or I.SHARP_UPRIGHTS_TOO_SHORT_SWITCH(), val)

    def test_every_sharp_of_his_is_left_alone_on_both_publishers(self):
        right = [c for c in UPRIGHTS if c["strokes"] == "strokes right"]
        self.assertEqual({c["plate"] for c in right}, {"litolff-fullsize", "brahms"})
        for c in right:
            self.assertEqual(c["his_alteration"], "#", _name(c))
            self.assertGreaterEqual(c["upright_sp"], ST.SHARP_UPRIGHT_MIN_SP, _name(c))
            self.assertIsNone(ST.sharp_uprights_too_short(c["owner_detail"]), _name(c))

    def test_the_two_bassoon_naturals_read_as_sharps_show_the_natural_first(self):
        """Full-size Litolff Bassoons bars 49 (his B natural) and 52 (his A natural): each written a sharp and held over ties for three bars."""
        reads = [c for c in UPRIGHTS if ST.sharp_uprights_too_short(c["owner_detail"])]
        self.assertEqual(sorted((c["instrument"], c["bar"]) for c in reads), [("Bassoons", "49"), ("Bassoons", "52")])
        for c in reads:
            got = ST.sharp_uprights_too_short(c["owner_detail"])
            self.assertEqual((got["strokes"], got["others"], c["n_tied"]), ("#", c["his_alteration"], 1), _name(c))
            self.assertLess(got["upright_sp"], ST.SHARP_UPRIGHT_MIN_SP)

    def test_the_height_of_the_uprights_alone_is_what_separates_them(self):
        """THE CONTROL THAT FAILS WITHOUT THE CONDITION: his sharps with the shortest uprights (Litolff Cello 218, Brahms Flute 66) with the
        detector made to name a natural are still left alone -- and with a read's uprights made a sharp's height the read falls silent."""
        for c in UPRIGHTS:
            if c["strokes"] != "strokes right":
                continue
            bent = copy.deepcopy(c["owner_detail"])
            bent["family"]["detector_type"] = "natural"
            self.assertIsNone(ST.sharp_uprights_too_short(bent), _name(c))
        c = next(c for c in UPRIGHTS if c["bar"] == "49")
        bent = copy.deepcopy(c["owner_detail"])
        bent["family"]["features"]["stem_len_sp"] = [3.0, 2.9]
        self.assertIsNone(ST.sharp_uprights_too_short(bent))

    def test_never_where_the_detector_names_a_sharp_or_nothing_or_the_strokes_read_otherwise(self):
        c = next(c for c in UPRIGHTS if c["bar"] == "52")
        for cls in ("sharp", None, "unclear"):
            bent = copy.deepcopy(c["owner_detail"])
            bent["family"]["detector_type"] = cls
            self.assertIsNone(ST.sharp_uprights_too_short(bent), cls)
        bent = copy.deepcopy(c["owner_detail"])
        bent["family"]["why"] = "stagger_read"                 # a sharp the strokes read another way is not this rule's
        self.assertIsNone(ST.sharp_uprights_too_short(bent))
        bent = copy.deepcopy(c["owner_detail"])
        bent["family"]["features"]["stem_len_sp"] = [2.0]      # one upright measured: not two level uprights
        self.assertIsNone(ST.sharp_uprights_too_short(bent))
        self.assertIsNone(ST.flat_bowl_too_tall(c["owner_detail"]))    # and rule 2 says nothing about a sharp

    def test_it_runs_after_the_boxed_signs_own_rule_and_never_on_two_signs(self):
        E._ensure_rules()
        order = [r.consequence.value for r in E.execution_order()]
        i = order.index("narrow_sharp_uprights_too_short")
        self.assertGreater(i, order.index("apply_printed_accidental"))
        self.assertLess(i, order.index("narrow_by_another_staffs_sign"))
        for c in (x for x in UPRIGHTS if x["strokes"] == "strokes wrong"):
            self.assertIsNotNone(ST.sharp_uprights_too_short(c["owner_detail"], signs_on_the_note=1), _name(c))
            self.assertIsNone(ST.sharp_uprights_too_short(c["owner_detail"], signs_on_the_note=2), _name(c))

    def test_the_file_never_takes_this_narrowing_either(self):
        v = {"outcome": "narrowed", "decider": ST.SHORT_DECIDER, "reason": ST.SHORT_REASON_OPEN, "value": None}
        with self.assertRaises(RuntimeError):
            X.sign_two_readings_guess_of(_Rec(v), "glyph/2/0/3/0/14")
        v = {"outcome": "decided", "decider": X.SHARP_UPRIGHTS_TOO_SHORT_INFER_DECIDER, "value": "natural",
             "detail": {"strokes_alteration": "#", "accidental_glyph": "glyph/2/0/3/0/6"}}
        g = X.sign_two_readings_guess_of(_Rec(v), "glyph/2/0/3/0/14")
        self.assertEqual((g["rule"], len(g["candidates"])), ("choose_sharp_uprights_too_short", 2))
        self.assertEqual(g["chosen"]["value"], g["candidates"][0]["value"])


class _Rec:
    def __init__(self, verdict, pitch="A5"):
        self._v, self._p = verdict, pitch

    def verdict(self, q, sub):
        return self._v if q == Q.ACCIDENTAL else None

    def value(self, q, sub):
        return self._p if q == Q.PITCH else None


class TestTheFileNeverTakesAnOpenSign(unittest.TestCase):
    def test_a_narrowing_left_standing_raises(self):
        v = {"outcome": "narrowed", "decider": ST.DECIDER, "reason": ST.REASON_OPEN, "value": None}
        with self.assertRaises(RuntimeError):
            X.sign_two_readings_guess_of(_Rec(v), "glyph/3/1/7/3/5")

    def test_the_chosen_sign_is_blue_with_the_strokes_spelling_second(self):
        v = {"outcome": "decided", "decider": X.SIGN_TWO_READINGS_INFER_DECIDER, "value": "natural",
             "detail": {"strokes_alteration": "b", "accidental_glyph": "glyph/3/1/7/3/3"}}
        g = X.sign_two_readings_guess_of(_Rec(v), "glyph/3/1/7/3/5")
        self.assertEqual(g["rule"], "choose_sign_two_readings")
        self.assertEqual(len(g["candidates"]), 2)
        self.assertEqual(g["chosen"]["value"], g["candidates"][0]["value"])
        self.assertNotEqual(g["candidates"][0]["value"], g["candidates"][1]["value"])

    def test_any_other_verdict_is_not_this_rules(self):
        for v in (None, {"outcome": "decided", "decider": "apply_printed_accidental", "value": "b"},
                  {"outcome": "narrowed", "decider": "narrow_by_another_staffs_sign", "value": None}):
            self.assertIsNone(X.sign_two_readings_guess_of(_Rec(v), "glyph/3/1/7/3/5"))


if __name__ == "__main__":
    unittest.main()
