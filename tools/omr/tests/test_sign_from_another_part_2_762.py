"""ROADMAP 2.762 -- the sign another part prints (switch `OMR_SIGN_FROM_ANOTHER_PART`) and the leg beside the chord's stem
(`OMR_SIGN_LEG_IS_NOT_THE_CHORDS_STEM`), both built OFF. Every case is a named bar of the two plates: `data_sign_from_another_part_2762.json.gz`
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
from tools.omr.staged import sign_from_another_part as S
from tools.omr.staged.record import Outcome, Q, Subject

DATA = json.loads(gzip.open(pathlib.Path(__file__).parent / "data_sign_from_another_part_2762.json.gz", "rt").read())["cases"]
ON = {S.ENV: "1"}


class FakeLog:
    """The record rows of one real bar behind the three `Log` questions the plan asks."""

    def __init__(self, case):
        self.v, self.r = {}, {}
        for d in case["verdicts"]:
            sub = Subject.from_key(d["subject"])
            v = types.SimpleNamespace(id=d["id"], subject=sub, value=d["value"], detail=d["detail"] or {}, reason=d["reason"],
                                      decider=d["decider"], outcome=Outcome(d["outcome"]),
                                      candidates=tuple(types.SimpleNamespace(value=c["value"]) for c in d["candidates"] or ()))
            self.v[(d["quantity"], d["subject"])] = v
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


def partner_staves():
    return sorted({"staff/" + "/".join(p.split("/")[1:4]) for p in plan("bra_p4_oboe", 4, 1)[BRA]["partners"]})


def identity(log, **kw):
    for (q, _k), rows in log.r.items():
        if q == Q.DOCUMENT_IDENTITY:
            rows[-1].detail = dict(rows[-1].detail, **kw)


class TestSwitches(unittest.TestCase):
    def test_both_off_unless_named(self):
        for env, on in ((S.ENV, S.enabled), (S.LEG_ENV, S.leg_enabled)):
            for val, want in ((None, False), ("", False), ("0", False), ("no", False), ("1", True), ("on", True)):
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
        self.assertEqual(got["old_music"], "engraved_1870")

    def test_brahms_oboe_takes_the_flute_natural(self):
        got = plan("bra_p4_oboe", 4, 1)[BRA]
        self.assertEqual(got["alteration"], "natural")
        self.assertTrue(any(p.startswith("glyph/4/1/0/5/") for p in got["partners"]), got)
        self.assertEqual(got["old_music"], "composer_is_romantic")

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

    def test_year_unknown_or_after_1900(self):
        self.assertEqual(plan("lit_p2_violins", 2, 0, edit=lambda g: identity(g, composer="Nobody", publisher_year=None)), {})
        self.assertEqual(plan("lit_p2_violins", 2, 0, edit=lambda g: identity(g, composer="Nobody", publisher="X, 1926", publisher_year="1926")), {})
        self.assertIn(LIT, plan("lit_p2_violins", 2, 0, edit=lambda g: identity(g, composer="Nobody")))     # engraved 1870

    def test_must_stay_blue_brahms_cello_we_wrote_a_flat(self):
        self.assertNotIn("glyph/1/0/12/1/5", plan("bra_p1_cello", 1, 0))

    def test_must_stay_blue_litolff_rest_read_as_a_sharp(self):
        self.assertNotIn("glyph/1/0/7/8/3", plan("lit_p1_rest_as_sharp", 1, 0))


class _Rec:
    def __init__(self, confirm, acc):
        self.confirm, self.acc = confirm, acc

    def verdict(self, q, sub):
        return self.confirm.get(sub) if q == Q.SIGN_PRINTED_BY_ANOTHER_PART else None

    def value(self, q, sub):
        return self.acc.get(sub)


def _fields(partner_guesses, written="natural"):
    confirm = {"us": {"outcome": "decided", "value": "natural", "detail": {"partners": ["them"]}}}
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
