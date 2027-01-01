"""ROADMAP 2.762 -- the sign another part prints (switch `OMR_SIGN_FROM_ANOTHER_PART`) and the leg beside the chord's stem
(`OMR_SIGN_LEG_IS_NOT_THE_CHORDS_STEM`), both default ON 2027-01-01. Every case is a named bar of the two plates: `data_sign_from_another_part_2762.json.gz`
holds the record rows `sign_from_another_part` reads for that bar, cut from the 2026-12-31 landing read (nothing drawn, nothing edited in the
file; a control changes one fact of a real bar and says so). Probe EM (2.760) names the first two and the two that must stay blue."""
import copy
import gzip
import json
import os
import pathlib
import types
import unittest
from unittest import mock

from tools.omr.staged import export as X
from tools.omr.staged import part_transposition as PT
from tools.omr.staged import sign_from_another_part as S
from tools.omr.staged import record as R
from tools.omr.staged.record import Outcome, Q, Subject

DATA = json.loads(gzip.open(pathlib.Path(__file__).parent / "data_sign_from_another_part_2762.json.gz", "rt").read())["cases"]
ON = {S.ENV: "1"}


class FakeLog:
    """The record rows of one real bar behind the three `Log` questions the plan asks."""

    def __init__(self, case):
        self.v, self.r, self.ids = {}, {}, {}
        for d in case["verdicts"]:
            sub = Subject.from_key(d["subject"])
            v = types.SimpleNamespace(id=d["id"], subject=sub, value=d["value"], detail=d["detail"] or {}, reason=d["reason"],
                                      decider=d["decider"], outcome=Outcome(d["outcome"]), quantity=d["quantity"], basis=tuple(d.get("basis") or ()),
                                      candidates=tuple(types.SimpleNamespace(value=c["value"]) for c in d["candidates"] or ()))
            self.v[(d["quantity"], d["subject"])] = v
            self.ids[d["id"]] = v
        for d in case["rows"]:
            row = types.SimpleNamespace(id=d["id"], subject=Subject.from_key(d["subject"]), value=d["value"], detail=d["detail"] or {})
            self.r.setdefault((d["quantity"], d["subject"]), []).append(row)

    @staticmethod
    def _under(key, sub):
        top = sub.to_key()
        if top == "document":
            return True
        a, b = top.split("/")[1:], key.split("/")[1:]
        return b[: len(a)] == a

    def row(self, rid):
        return self.ids.get(rid)

    def verdict(self, q, sub):
        return self.v.get((q, sub.to_key()))

    def verdicts(self, q, sub, scope=None):
        return [v for (qq, k), v in self.v.items() if qq == q and self._under(k, sub)]

    def rows(self, q, sub, scope=None):
        return [r for (qq, k), rs in self.r.items() if qq == q and self._under(k, sub) for r in rs]


def plan(case, page, system, edit=None, env=ON):
    log = FakeLog(copy.deepcopy(DATA[case]))
    if edit:
        edit(log)
    with mock.patch.dict(os.environ, env):
        return S.system_plan(log, Subject.from_key("system/%d/%d" % (page, system)))


LIT = "glyph/2/0/8/4/4"        # Litolff p2, Violin II: the natural Violin I prints above at the same beat
BRA = "glyph/4/1/1/5/2"        # Brahms p4, Oboe: a B natural with broken ink; the flute prints the same above


def filed(case, page, system, edit=None):
    """What EVALUATE's rule files where the year keeps it out: [(outcome, reason)]."""
    from tools.omr.staged import consequences as C
    log = FakeLog(copy.deepcopy(DATA[case]))
    if edit:
        edit(log)
    got = []
    log._next_id = lambda prefix: prefix + ":x"
    log.record = lambda v: got.append((v.outcome, v.reason)) or v
    with mock.patch.dict(os.environ, ON):
        C.confirm_sign_by_another_part(log, Subject.from_key("system/%d/%d" % (page, system)), types.SimpleNamespace(id="vrd:col"))
    return got


def partner_staves():
    return sorted({"staff/" + "/".join(p.split("/")[1:4]) for p in plan("bra_p4_oboe", 4, 1)[BRA]["partners"]})


def identity(log, **kw):
    for (q, _k), rows in log.r.items():
        if q == Q.DOCUMENT_IDENTITY:
            rows[-1].detail = dict(rows[-1].detail, **kw)


class TestSwitches(unittest.TestCase):
    def test_both_on_unless_turned_off(self):
        for env, on in ((S.ENV, S.enabled), (S.LEG_ENV, S.leg_enabled)):
            for val, want in ((None, True), ("", True), ("1", True), ("0", False), ("no", False), ("off", False), ("false", False)):
                e = {k: v for k, v in os.environ.items() if k != env}
                if val is not None:
                    e[env] = val
                with mock.patch.dict(os.environ, e, clear=True):
                    self.assertEqual(on(), want, (env, val))

    def test_off_files_nothing(self):
        self.assertEqual(plan("lit_p2_violins", 2, 0, env={S.ENV: "0"}), {})


class TestAnotherPartPrintsTheSign(unittest.TestCase):
    def test_litolff_violin_two_takes_violin_one_natural(self):
        got = plan("lit_p2_violins", 2, 0)[LIT]
        self.assertEqual(got["alteration"], "natural")
        self.assertTrue(any(p.startswith("glyph/2/0/7/4/") for p in got["partners"]), got)
        self.assertEqual(got["old_music"], "composed 1808, before 1900")
        self.assertEqual(got["reason"], S.REASON_OCTAVE)       # Violin I stands an octave above: named, stays blue
        self.assertEqual(got["partners_same_pitch"], [])

    def test_brahms_oboe_takes_the_flute_natural(self):
        got = plan("bra_p4_oboe", 4, 1)[BRA]
        self.assertEqual(got["alteration"], "natural")
        self.assertTrue(any(p.startswith("glyph/4/1/0/5/") for p in got["partners"]), got)
        self.assertEqual(got["old_music"], "composed 1876, before 1900")
        self.assertEqual(got["reason"], S.REASON_OWN)          # the flute stands at the same pitch
        self.assertTrue(any(p.startswith("glyph/4/1/0/5/") for p in got["partners_same_pitch"]), got)

    def test_the_same_bar_another_beat_does_not_count(self):
        partners = plan("bra_p4_oboe", 4, 1)[BRA]["partners"]

        def shift(log):                                # the partner's head moved a beat along (its box only says which column)
            for p in partners:
                for row in log.r[(Q.GLYPH_BOX, p)]:
                    b = row.detail["bbox_page_px"]
                    row.detail = dict(row.detail, bbox_page_px=[b[0] + 400, b[1], b[2] + 400, b[3]], x_center_page=row.detail["x_center_page"] + 400)
        self.assertNotIn(BRA, plan("bra_p4_oboe", 4, 1, edit=shift))

    def test_no_sign_on_our_note_nothing_is_supplied(self):
        def bare(log):
            for (q, k), v in list(log.v.items()):
                if q == Q.ACCIDENTAL_OWNER and v.value == BRA:
                    del log.v[(q, k)]
            v = log.v[(Q.ACCIDENTAL, BRA)]
            v.detail = dict(v.detail, printed=False, accidental_glyph=None)
        self.assertNotIn(BRA, plan("bra_p4_oboe", 4, 1, edit=bare))

    def test_a_transposing_partner_written_alike_but_sounding_otherwise(self):
        def clarinet(log):                             # every partner's staff read as a part in B flat: its written B sounds A
            for staff in partner_staves():
                v = log.v[(Q.PART_TRANSPOSITION, staff)]
                v.value = dict(v.value, diatonic=int(v.value["diatonic"]) - 1, chromatic=int(v.value["chromatic"]) - 2)
        self.assertNotIn(BRA, plan("bra_p4_oboe", 4, 1, edit=clarinet))

    def test_a_partner_whose_transposition_is_not_known(self):
        def unknown(log):
            for staff in partner_staves():
                v = log.v[(Q.PART_TRANSPOSITION, staff)]
                v.outcome, v.value, v.reason = Outcome.ABSTAINED, None, "no_pitch_printed_yet_for_its_part"
        self.assertNotIn(BRA, plan("bra_p4_oboe", 4, 1, edit=unknown))

    def test_composed_before_1900_fires_whatever_the_plate_says(self):
        got = plan("bra_p4_oboe", 4, 1, edit=lambda g: identity(g, composer="Nobody", publisher="X, 1926", publisher_year="1926"))
        self.assertIn(BRA, got)

    def test_composed_1900_or_later_does_not_fire_and_says_so(self):
        for year in (1900, 1926):
            with mock.patch.object(PT, "composed_year", lambda *_a: year):
                self.assertEqual(plan("bra_p4_oboe", 4, 1), {})
                self.assertEqual(filed("bra_p4_oboe", 4, 1), [(Outcome.ABSTAINED, S.REASON_NOT_OLD)])

    def test_no_composed_year_on_file_does_not_fire_and_says_so(self):
        def unfiled(g):                      # a romantic composer and an 1870 plate: neither stands in for the year
            identity(g, work_id="brahms--symphony-9", publisher="X, 1870", publisher_year="1870")
        self.assertEqual(plan("bra_p4_oboe", 4, 1, edit=unfiled), {})
        self.assertEqual(filed("bra_p4_oboe", 4, 1, edit=unfiled), [(Outcome.ABSTAINED, S.REASON_NO_YEAR)])

    def test_the_years_on_file_for_the_two_scores(self):
        self.assertEqual(PT.composed_year("beethoven--symphony-5"), 1808)
        self.assertEqual(PT.composed_year("brahms--symphony-1"), 1876)
        self.assertIsNone(PT.composed_year("brahms--symphony-9"))

    def test_never_from_a_partner_whose_own_sign_is_guessed(self):
        """Litolff p5 Oboe bar 170: the only partner is the bassoon's A, whose flat is itself a blue guess (he reads A natural there)."""
        def as_evaluate_sees_it(log):        # the saved record holds INFER's later choice; at EVALUATE the oboe's sign is still open
            v = log.v[(Q.ACCIDENTAL, "glyph/5/1/1/12/2")]
            v.outcome, v.value, v.candidates = Outcome.NARROWED, None, tuple(types.SimpleNamespace(value=c) for c in ("b", "natural"))
        self.assertNotIn("glyph/5/1/1/12/2", plan("lit_p5_partner_guessed", 5, 1, edit=as_evaluate_sees_it))
        with mock.patch.object(S, "sign_is_guessed", lambda *_a: False):                 # the check that keeps it out can fail
            self.assertIn("glyph/5/1/1/12/2", plan("lit_p5_partner_guessed", 5, 1, edit=as_evaluate_sees_it))

    def test_must_stay_blue_brahms_cello_we_wrote_a_flat(self):
        self.assertNotIn("glyph/1/0/12/1/5", plan("bra_p1_cello", 1, 0))

    def test_must_stay_blue_litolff_rest_read_as_a_sharp(self):
        self.assertNotIn("glyph/1/0/7/8/3", plan("lit_p1_rest_as_sharp", 1, 0))


class TestInferNamesTheSign(unittest.TestCase):
    """The real Litolff p2 Violin II note and the real Brahms p4 oboe note, their sign taken as left open (the one fact changed)."""

    def _choose(self, case, page, system, key, cands):
        from tools.omr.staged import inferences as INF
        got = plan(case, page, system)[key]
        log = FakeLog(copy.deepcopy(DATA[case]))
        v = log.v[(Q.ACCIDENTAL, key)]
        v.outcome, v.value, v.candidates, v.basis = Outcome.NARROWED, None, tuple(types.SimpleNamespace(value=c) for c in cands), ()
        sub = Subject.from_key(key)
        log.v[(Q.SIGN_PRINTED_BY_ANOTHER_PART, key)] = types.SimpleNamespace(
            id="vrd:x", subject=sub, value=got["alteration"], outcome=Outcome.DECIDED,
            detail={k: got[k] for k in ("partners", "partners_same_pitch")})
        return [p for p in INF.choose_sign_another_part_prints(log, sub.at(R.Kind.STAFF)) if p.subject == sub]

    def test_an_octave_partner_names_it(self):
        p, = self._choose("lit_p2_violins", 2, 0, LIT, ("b", "natural"))
        self.assertEqual((p.value, p.reason, p.detail["other_alterations"]), ("natural", "named_by_another_part_an_octave_away", ["b"]))

    def test_a_same_pitch_partner_names_it(self):
        p, = self._choose("bra_p4_oboe", 4, 1, BRA, ("b", "natural"))
        self.assertEqual((p.value, p.reason), ("natural", "named_by_another_part_at_the_same_pitch"))

    def test_never_a_sign_that_was_not_a_candidate(self):
        self.assertEqual(self._choose("bra_p4_oboe", 4, 1, BRA, ("b", "#")), [])


class TestTheRealLogTakesTheChoice(unittest.TestCase):
    """The confirmation was reached through the open verdict the choice replaces: the real Log refuses a choice resting on it."""

    def test_infer_supersedes_the_open_sign(self):
        from tools.omr.staged import infer as IN, inferences as INF
        from tools.omr.staged.record import Candidate, Log, Verdict
        log = Log()
        sub = Subject.from_key(LIT)

        def file(q, outcome, value, decider, basis=(), candidates=(), detail=None):
            return log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=q, outcome=outcome, value=value, decider=decider,
                                      reason="test", considered=tuple(basis), basis=tuple(basis), candidates=tuple(candidates),
                                      detail=detail or {}))
        acc = file(Q.ACCIDENTAL, Outcome.NARROWED, None, "respell_accidental", detail={"printed": True},
                   candidates=(Candidate(value="b", support=1.0), Candidate(value="natural", support=1.0)))
        file(Q.SIGN_PRINTED_BY_ANOTHER_PART, Outcome.DECIDED, "natural", S.DECIDER, basis=(acc.id,),
             detail={"partners": ["glyph/2/0/7/4/3"], "partners_same_pitch": []})
        log.freeze()
        rule, = [r for r in IN.RULES if r.inference.value == S.INFER_RULE]
        report = IN.Report()
        prop, = INF.choose_sign_another_part_prints(log, sub.at(R.Kind.STAFF))
        self.assertIsNotNone(IN._admit(log, rule, prop, report))
        got = log.verdict(Q.ACCIDENTAL, sub)
        self.assertEqual((got.value, got.decider), ("natural", "infer:" + S.INFER_RULE))
        self.assertTrue(got.detail["printed"])          # the natural is still drawn: it stands on this note


class _Rec:
    def __init__(self, confirm, acc):
        self.confirm, self.acc = confirm, acc

    def verdict(self, q, sub):
        return self.confirm.get(sub) if q == Q.SIGN_PRINTED_BY_ANOTHER_PART else None

    def value(self, q, sub):
        return self.acc.get(sub)


def _fields(partner_guesses, written="natural", same=("them",)):
    confirm = {"us": {"outcome": "decided", "value": "natural", "detail": {"partners": ["them"], "partners_same_pitch": list(same)}}}
    mine = [{"rule": "accidental_family", "quantity": Q.ACCIDENTAL, "candidates": []}]
    with mock.patch.object(X, "_all_guesses_of", lambda rec, sub: list(mine) if sub == "us" else list(partner_guesses)):
        return X._guess_fields(_Rec(confirm, {"us": written}), "us")


class TestExportDropsTheDoubt(unittest.TestCase):
    def test_a_clear_partner_writes_ours_black(self):
        self.assertEqual(_fields([]), {})

    def test_a_partner_blue_only_for_its_slur_is_clear(self):
        self.assertEqual(_fields([{"rule": "arc_follows", "quantity": Q.ARC_KIND}]), {})

    def test_a_guessed_partner_leaves_ours_blue(self):
        for q in (Q.ACCIDENTAL, Q.PITCH):
            self.assertEqual(_fields([{"rule": "accidental_family", "quantity": q}])["guess"]["rule"], "accidental_family")

    def test_a_partner_only_an_octave_away_leaves_ours_blue(self):
        self.assertEqual(_fields([], same=())["guess"]["rule"], "accidental_family")

    def test_never_where_we_write_another_sign(self):
        self.assertEqual(_fields([], written="b")["guess"]["rule"], "accidental_family")


class TestTheLegBesideTheStem(unittest.TestCase):
    """Litolff p5: a chord with a natural before its lower note; the upper head touches the natural's leg and the chord's stem."""

    def _ask(self, head, edit=None):
        case = DATA["lit_p45_leg"]
        v = {(d["quantity"], d["subject"]): d for d in case["verdicts"]}
        rows = {d["subject"]: d["detail"] for d in case["rows"] if d["quantity"] == Q.NOTE_STEM_AT}
        joins = copy.deepcopy(rows[head]["joins"])
        detail = v[(Q.HEAD_STEM, head)]["detail"]

        def sign_of(k):
            o = v.get((Q.ACCIDENTAL_OWNER, k))
            return (o["value"], o["detail"]["family"]) if o else None

        def stem_of(note):
            o = v.get((Q.HEAD_STEM, note))
            return o["value"] if o and o["outcome"] == "decided" else None
        if edit:
            edit(joins)
        return S.leg_belongs_to_the_sign(head, detail, joins, sign_of, stem_of)

    def test_the_leg_of_the_natural_is_not_a_second_stem(self):
        self.assertTrue(self._ask("glyph/5/0/2/8/1"))

    def test_never_where_another_head_stands_on_the_upright(self):
        def other(joins):
            [j for j in joins if j.get("in_sign_box")][0]["stem_heads"] = [{"key": "glyph/5/0/2/8/9"}]
        self.assertFalse(self._ask("glyph/5/0/2/8/1", other))

    def test_never_where_the_upright_runs_on_past_the_sign(self):
        def long_(joins):
            j = [j for j in joins if j.get("in_sign_box")][0]
            j["line_rows"] = [j["line_rows"][0], j["line_rows"][1] + 120]
        self.assertFalse(self._ask("glyph/5/0/2/8/1", long_))

    def test_never_where_the_stem_kept_only_nearly_touches(self):
        def weak(joins):
            [j for j in joins if not j.get("in_sign_box")][0]["by"] = "hair"
        self.assertFalse(self._ask("glyph/5/0/2/8/1", weak))


if __name__ == "__main__":
    unittest.main()
