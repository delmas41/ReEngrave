"""ROADMAP 2.588 round 4 (flag OMR_WORD_INK_ECHO_ALL_WORDS, default ON since 2026-12-18): the closer look across a system may write ANY playing word (Sean 2026-12-18
"yes any word"), pizz. and arco only on a string staff (Sean 2026-12-12: "Pizz can only belong to strings - never a timp").

REAL PIXELS (CLAUDE rule 7), Brahms p1 system 0, bar 11 (staves Timpani .. Cello), the ink as the word reader sees it (render < 180), each staff's own lines and the
READ word rows and echoes from a saved gather (`data_word_ink_echo_all_words_2_588r4_brahms_p1.json`). Sean's bar truth (`data/hand-truth/bars/imslp317803/1.json`): bar 11
prints `arco` and `espr.` on both Violins, Viola and Cello; NOTHING on Timpani (staff 8) or the winds. The Violin II's READ `espr` is the template; the echoes are
recomputed here from the pixels (`word_near_miss.ink_echoes`), then the adjudicator `text._ink_echo_words` is asked, on a fake Evidence, for each staff.
- (a) the Viola's `espr` (tile 1 of `out/print/2588-r3/same_word_up_and_down_the_system.key.json`, lost today): written with the switch ON, not OFF.
- (b) a sibling's non-dynamic word, nothing printed on THIS staff: the Timpani and the winds get nothing; shown able to fail (the likeness floor lowered, they would).
- (c) the string rule: a READ `arco` on a string staff found by ink on a staff that is not a string staff: nothing; with the never removed it is written."""
from __future__ import annotations
import base64, json, os, pathlib, unittest
from types import SimpleNamespace as NS
from unittest import mock
import numpy as np
from tools.omr.types import Staff
from tools.omr.staged import word_near_miss as WN
from tools.omr.staged import record as R
from tools.omr.staged.record import Kind, Q, Subject
from tools.omr.staged.adjudicators import text as TX

D = json.loads(pathlib.Path(__file__).with_name("data_word_ink_echo_all_words_2_588r4_brahms_p1.json").read_text())
OX, OY = D["origin"]
INK = np.unpackbits(np.frombuffer(base64.b64decode(D["bits"]), np.uint8))[: D["shape"][0] * D["shape"][1]].reshape(D["shape"]).astype(bool)
STAVES = [Staff(page_index=1, staff_index=s["page_staff_index"], line_ys=[y - OY for y in s["line_ys"]], x_start=0, x_end=INK.shape[1], system_index=0)
          for s in D["staves"]]
REC_OF = {s["page_staff_index"]: s["staff"] for s in D["staves"]}
CELL = 3


def _row(subject):
    w = next(w for w in D["words"] if w["subject"] == subject)
    return w


def _echo_rows(subject_row, family_of=None):
    """The READ word rows of the system, the chosen one carrying echoes recomputed from the pixels (bar 11 = cell 3)."""
    rows = []
    for w in D["words"]:
        d = dict(w["detail"])
        if w["subject"] == subject_row:
            b = d["bbox_page_px"]
            src_staff = int(w["subject"].split("/")[3])
            page_idx = next(s["page_staff_index"] for s in D["staves"] if s["staff"] == src_staff)
            box = [b[0] - OX, b[1] - OY, b[2] - OX, b[3] - OY]
            d["ink_echoes"] = [dict(e, staff="staff/1/0/%d" % REC_OF[e["staff_on_page"]], cell=CELL,
                                    box=[e["box"][0] + OX, e["box"][1] + OY, e["box"][2] + OX, e["box"][3] + OY])
                               for e in WN.ink_echoes(INK, STAVES, box, page_idx)]
        else:
            d["ink_echoes"] = []
        rows.append(NS(id=w["subject"], value=w["value"], detail=d, subject=Subject.from_key(w["subject"])))
    return rows


class FakeEv:
    def __init__(self, staff, rows, families=None, glyphs=None):
        self.subject = R.cell(1, 0, staff, CELL)
        self._rows, self._fam = rows, dict(D["families"], **(families or {}))
        self._glyphs = D["glyphs"] if glyphs is None else glyphs

    def rows(self, q, scope=None, subject=None):
        if q == Q.DIRECTION_WORD:
            return self._rows
        if q == Q.GLYPH_BOX:
            return [NS(id=g["subject"], value=g["value"], detail={"bbox_page_px": g["bbox"]}, subject=Subject.from_key(g["subject"])) for g in self._glyphs]
        return []

    def verdict(self, q, subject=None):
        if q == Q.INSTRUMENT and subject is not None:
            f = self._fam.get(str(subject.staff))
            return NS(value={"family": f[0], "name": f[1]}) if f else None
        return None

    def verdicts(self, q, scope=None, subject=None):
        return []


def _write(staff, subject_row, on, **kw):
    ev = FakeEv(staff, _echo_rows(subject_row), **kw)
    env = {WN.ALL_WORDS_ENV: "1" if on else "0"}
    with mock.patch.dict(os.environ, env):
        return TX._ink_echo_words(ev, "staff/1/0/%d" % staff, [])


ESPR, ARCO = "glyph/1/0/10/3/90013", "glyph/1/0/11/3/90012"


class T(unittest.TestCase):
    def test_a_viola_espr_written_only_with_the_switch(self):
        self.assertEqual(_write(11, ESPR, on=False), [])                       # today: lost
        got = _write(11, ESPR, on=True)
        self.assertEqual([g["text"] for g in got], ["espr"])
        self.assertEqual(got[0]["rule"], "same_word_by_its_ink")
        self.assertGreaterEqual(got[0]["witness"]["ink_score"], WN.ECHO_MIN)
        self.assertEqual(got[0]["box"][:2], [3171, 3451])                      # the place the sheet's tile 1 shows

    def test_b_a_weaker_echo_on_a_staff_with_no_word_is_not_written(self):
        # Timpani bar 11: nothing printed (his truth). The Violin II's `espr` stands there at likeness 0.646, a real place BELOW the landed floor 0.80.
        e = {x["staff"]: x["score"] for r in _echo_rows(ESPR) if r.id == ESPR for x in r.detail["ink_echoes"]}
        self.assertTrue(0.60 <= e["staff/1/0/8"] < WN.ECHO_MIN, e)
        self.assertEqual(_write(8, ARCO, on=True), [])
        self.assertEqual(_write(8, ESPR, on=True), [])

    def test_b_is_able_to_fail(self):
        # with the likeness floor lowered to 0.55 the same pixels write `espr` on the Timpani staff, which prints none
        with mock.patch.object(WN, "ECHO_MIN", 0.55):
            wrote = [s for s in (8,) if _write(s, ARCO, on=True) or _write(s, ESPR, on=True)]
        self.assertTrue(wrote, "the control cannot fail")

    def test_c_arco_only_on_a_string_staff(self):
        self.assertEqual([g["text"] for g in _write(9, ARCO, on=True)], ["arco"])           # Violin: a string staff
        for fam in (["percussion", "Timpani"], ["woodwind", "Flute"], ["brass", "Horn"], None):
            ev_fam = {"9": fam} if fam else {"9": [None, None]}
            self.assertEqual(_write(9, ARCO, on=True, families=ev_fam), [], fam)             # never on a staff not KNOWN to be strings

    def test_c_is_able_to_fail(self):
        # two witnesses refuse arco on a staff known to be another family: the terms library (`_held_back`) and the echo's own string rule;
        # a staff whose family is UNKNOWN is refused by the string rule alone. Each is removed in turn and the word is written.
        unknown = {"9": [None, None]}
        with mock.patch.object(WN, "is_string_only_word", lambda t: False):
            self.assertEqual([g["text"] for g in _write(9, ARCO, on=True, families=unknown)], ["arco"])
        with mock.patch.object(WN, "is_string_only_word", lambda t: False), mock.patch.object(TX, "_held_back", lambda ev, w: None):
            self.assertEqual([g["text"] for g in _write(9, ARCO, on=True, families={"9": ["percussion", "Timpani"]})], ["arco"])

    def test_never_over_a_noteheads_ink(self):
        # BUILT, NOT FROM A JUDGED CASE: no echo at 0.80 or more on Brahms p1 or Litolff p8, p9 has a detected notehead/flag/rest/accidental box over a
        # quarter of its place (checked on all three pages). The notehead box is constructed over a real passing echo place (Brahms p1 Viola `espr`).
        b = _write(11, ESPR, on=True)[0]["box"]
        head = {"subject": "glyph/1/0/11/3/1", "value": ["noteheadBlack"], "bbox": [b[0] + 20, b[1] + 5, b[2] - 20, b[3] - 5]}
        self.assertEqual(_write(11, ESPR, on=True, glyphs=[head]), [])
        with mock.patch.object(TX, "_ECHO_CLAIMING_GLYPHS", ("none",)):
            self.assertTrue(_write(11, ESPR, on=True, glyphs=[head]))                   # able to fail

    def test_off_reach_is_dynamic_words_only(self):
        # default ON since 2026-12-18; `0` turns it off and the OFF reach (dynamic words only) is unchanged.
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(WN.ALL_WORDS_ENV, None)
            self.assertTrue(WN.echo_all_words_enabled())
            self.assertTrue(WN.echo_reaches("espr"))
        with mock.patch.dict(os.environ, {WN.ALL_WORDS_ENV: "0"}):
            self.assertFalse(WN.echo_all_words_enabled())
            self.assertFalse(WN.echo_reaches("espr"))
            self.assertTrue(WN.echo_reaches("cresc."))
        with mock.patch.dict(os.environ, {WN.ALL_WORDS_ENV: "1"}):
            self.assertTrue(WN.echo_reaches("espr"))

    def test_string_only_words(self):
        for w in ("pizz.", "A PIZZ.", "arco", "Arco.", "col arco"):
            self.assertTrue(WN.is_string_only_word(w), w)
        for w in ("espr.", "dolce", "cresc.", "marc."):
            self.assertFalse(WN.is_string_only_word(w), w)


# ---- Litolff p9 bar 254, real pixels: `Pizz` READ on the Contrabass staff (staff 11), found by ink on the Cello staff (10) at likeness 0.849.
# His truth (`data/hand-truth/bars/imslp984073/9.json`): pizz. printed on Viola, Cello and Contrabass in bar 254. A page gathered alone names
# none of its string staves (instrument: no evidence), so the echo cannot know staff 10 is a string staff and abstains; named (Cello), it writes.
L9 = json.loads(pathlib.Path(__file__).with_name("data_word_ink_echo_all_words_2_588r4_litolff_p9.json").read_text())


class T9(unittest.TestCase):
    def _go(self, family, on=True):
        ox, oy = L9["origin"]
        ink = np.unpackbits(np.frombuffer(base64.b64decode(L9["bits"]), np.uint8))[: L9["shape"][0] * L9["shape"][1]].reshape(L9["shape"]).astype(bool)
        staves = [Staff(page_index=9, staff_index=s["page_staff_index"], line_ys=[y - oy for y in s["line_ys"]], x_start=0, x_end=ink.shape[1], system_index=0)
                  for s in L9["staves"]]
        w = next(w for w in L9["words"] if w["value"] == "Pizz")
        b = w["detail"]["bbox_page_px"]
        src = int(w["subject"].split("/")[3])
        ech = [dict(e, staff="staff/9/0/%d" % e["staff_on_page"], cell=7, box=[e["box"][0] + ox, e["box"][1] + oy, e["box"][2] + ox, e["box"][3] + oy])
               for e in WN.ink_echoes(ink, staves, [b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy], src)]
        row = NS(id=w["subject"], value="Pizz", detail=dict(w["detail"], ink_echoes=ech), subject=Subject.from_key(w["subject"]))
        ev = FakeEv.__new__(FakeEv)
        ev.subject, ev._rows, ev._glyphs = R.cell(9, 0, 10, 7), [row], []
        ev._fam = {"10": family} if family else {}
        with mock.patch.dict(os.environ, {WN.ALL_WORDS_ENV: "1" if on else "0"}):
            return TX._ink_echo_words(ev, "staff/9/0/10", [])

    def test_pizz_on_a_staff_not_known_to_be_strings_is_not_written(self):
        self.assertEqual(self._go(None), [])

    def test_pizz_on_a_named_string_staff_is_written(self):
        self.assertEqual([g["text"] for g in self._go(["string", "Cello"])], ["Pizz"])
        self.assertEqual(self._go(["string", "Cello"], on=False), [])

    def test_never_pizz_on_a_timpani_staff(self):
        self.assertEqual(self._go(["percussion", "Timpani"]), [])
        with mock.patch.object(WN, "is_string_only_word", lambda t: False), mock.patch.object(TX, "_held_back", lambda ev, w: None):
            self.assertEqual([g["text"] for g in self._go(["percussion", "Timpani"])], ["Pizz"])      # able to fail


# ---- Litolff p11 bar 231 (system 1, cell 11), the READ rows and echoes of the saved shared reading (main 6937ae882). The Cello staff (10) has no word of its own
# there; `cresc.` (staff 9) and a truncated `Cres` (staff 8) both echo onto it. With the switch ON `Cres` is a word the echo may write; it must not make the
# landed `cresc.` "cannot tell": the switch may add words, never take one away (the first full replay lost two `cresc.` this way).
P11 = json.loads(pathlib.Path(__file__).with_name("data_word_ink_echo_all_words_2_588r4_litolff_p11_rows.json").read_text())


class T11(unittest.TestCase):
    def _go(self, on, staff):
        rows = [NS(id=w["subject"], value=w["value"], detail=w["detail"], subject=Subject.from_key(w["subject"])) for w in P11]
        ev = FakeEv.__new__(FakeEv)
        ev.subject, ev._rows, ev._glyphs, ev._fam = R.cell(11, 1, staff, 11), rows, [], {}
        with mock.patch.dict(os.environ, {WN.ALL_WORDS_ENV: "1" if on else "0"}):
            return [g["text"] for g in TX._ink_echo_words(ev, "staff/11/1/%d" % staff, [])]

    def test_the_switch_never_takes_a_landed_word_away(self):
        for staff in (7, 10):
            off = self._go(False, staff)
            self.assertTrue(off, staff)                                             # landed: a `cresc.` is written there
            self.assertEqual(self._go(True, staff), off, staff)


# ---- the spelling pick is repeatable: Litolff p6 bar 100 (system 1, cell 8), Viola staff 9. Three staves read `Cresc.` three ways (`Crésc.`, `CRESC.`, `Crésc`), a
# three-way tie that `max(set(texts), ...)` broke by hash order (two runs of one record wrote `CRESC.` and `Crésc.`). The pick is now: most staves; else the
# spelling of the sibling whose own ink matched this staff's best; else the staff nearest above.
P6 = pathlib.Path(__file__).with_name("data_word_ink_echo_all_words_2_588r4_litolff_p6_rows.json")
_P6_CODE = """
import json, sys, os
from types import SimpleNamespace as NS
from tools.omr.staged import record as R
from tools.omr.staged.record import Subject
from tools.omr.staged.adjudicators import text as TX
rows = [NS(id=w["subject"], value=w["value"], detail=w["detail"], subject=Subject.from_key(w["subject"])) for w in json.load(open(sys.argv[1]))]
class Ev:
    subject = R.cell(6, 1, 9, 8)
    def rows(self, q, scope=None, subject=None): return rows if str(q).endswith("direction_word") or getattr(q, "value", "") == "direction_word" else []
    def verdict(self, *a, **k): return None
    def verdicts(self, *a, **k): return []
print([g["text"] for g in TX._ink_echo_words(Ev(), "staff/6/1/9", [])])
"""


class TSpelling(unittest.TestCase):
    def _run(self, seed):
        import subprocess, sys
        root = pathlib.Path(__file__).resolve().parents[3]
        r = subprocess.run([sys.executable, "-c", _P6_CODE, str(P6)], cwd=str(root), capture_output=True, text=True,
                           env=dict(os.environ, PYTHONHASHSEED=str(seed), OMR_WORD_INK_ECHO="1"))
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        return r.stdout.strip().splitlines()[-1]

    def test_same_spelling_whatever_the_hash_seed(self):
        got = {self._run(seed) for seed in (0, 1, 2, 3, 7, 11)}
        self.assertEqual(len(got), 1, got)
        self.assertEqual(got, {"['Crésc']"})                      # the sibling whose ink matched best (0.905) names the spelling


if __name__ == "__main__":
    unittest.main()
