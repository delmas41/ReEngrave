"""ROADMAP 2.627 -- THE RESTING PLAYER'S WHOLE REST IS THAT PLAYER'S WHOLE BAR (`OMR_RESTING_PLAYERS_WHOLE_BAR`, landed ON 2026-12-23). STAGED.

Sean: *"A whole rest means the BAR whatever the meter"* (page-facts §1); 2026-12-15 *"If it's below a line, then it's a whole."*; 2026-12-18,
on the Oboe bar 167 block hanging under a line beneath the notes, *"Yes whole rest."*; 2026-11-17 (page-facts §1, his confirmed wording) two
whole-rest readings in one bar are one printed rest seen twice. In a musician's words: a whole rest hanging below a line, in a bar where the
other player plays, is the resting player's whole bar -- from beat 1, in its own voice, sized to the meter.

Every control is a REAL mark (fixture `resting_players_whole_bar_2_627.json.gz`): GATHER rows cut from the full-size Litolff and Brahms
records (the rest's box, its strokes, its page stroke, the page claims naming it) and the very inputs EXPORT's own-voice step received on
those pages; bar names are his bar truth's. Each step's control fails with the flag off.
"""
from __future__ import annotations

import collections
import dataclasses
import gzip
import json
import os
import pathlib
import types
import unittest
from unittest import mock

from tools.omr.staged import adjudicators  # noqa: F401 -- registers decisions
from tools.omr.staged import beam_strokes as BS
from tools.omr.staged import export as E
from tools.omr.staged.adjudicate import Evidence, REGISTRY
from tools.omr.staged.adjudicators import rhythm as R
from tools.omr.staged.record import Log, Q, Subject

FX = json.loads(gzip.decompress((pathlib.Path(__file__).parent / "fixtures" / "resting_players_whole_bar_2_627.json.gz").read_bytes()))
HALF_ROWS = [r for r in json.loads((pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "rest-line-and-side-2531-2026-12"
                                    / "real_rows.json").read_text()) if r["truth"] == "half"]
FLAG = R.RESTING_PLAYERS_WHOLE_BAR_ENV


def _on(on: bool):
    return mock.patch.dict(os.environ, {FLAG: "1" if on else "0"})


# ── step (a): ADJUDICATE -- the rest's own page-box claim is the rest's ink ─────────────────────────────────────────────────────

def _ink_ev(glyph: str) -> Evidence:
    log = Log()
    for r in FX["ink"][glyph]["rows"]:
        det = {k: v for k, v in (r["detail"] or {}).items() if k not in ("score", "derived_from")}
        log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"] or "fixture", frame=r["frame"] or "page", **det)
    log.freeze()
    return Evidence(log, Subject.from_key(glyph), REGISTRY[Q.DURATION])


def _box_class(glyph: str) -> str:
    return next(r["value"][0] for r in FX["ink"][glyph]["rows"] if r["quantity"] == "glyph_box")


def _line_and_side(glyph: str, on: bool, family_from_run: bool = False):
    ev = _ink_ev(glyph)
    detail = {}
    with _on(on):
        R._PAGE_INK_MEMO["log"] = None
        if family_from_run:
            # the run's own settled owner for this stroke (the cell's `Q.STROKE_OWNER` verdict, filed in ADJUDICATE): the page view as the
            # run read it, with that family
            pink = R._page_ink(ev, ev.subject.page)
            views = [dataclasses.replace(v, family=FX["ink"][glyph]["run_family"]) for v in pink["views"]]
            with mock.patch.object(R, "_page_ink", return_value={"views": views}):
                got = R._rest_by_line_and_side(ev, types.SimpleNamespace(value=_box_class(glyph)), R.SLOT_NEITHER, 0, [], detail)
        else:
            got = R._rest_by_line_and_side(ev, types.SimpleNamespace(value=_box_class(glyph)), R.SLOT_NEITHER, 0, [], detail)
    return got, detail.get("line_and_side") or {}


class RestClaimIsTheRestsOwnInk(unittest.TestCase):
    LOST = ("glyph/5/1/0/8/4", "glyph/7/0/0/17/4")       # Litolff Flute 166 `D6/4 r/4 || R`, Flute 223 `D6/2 || R`

    # ROADMAP 2.721 (`OMR_SMALL_PRINT_RULES`, default OFF) reads the rest in these two tests' bars: his truth has a whole rest in each (Flute 166, 223, 284;
    # Brahms p4 Contrabassoon 77). They hold what 2.627 does alone, so they run with 2.721 unset; its own controls are in test_small_rules_2_721.py.
    @mock.patch.dict(os.environ, {"OMR_SMALL_PRINT_RULES": "0"})
    def test_off_the_rests_own_claim_is_read_as_another_marks_ink(self):
        for g in self.LOST:
            got, m = _line_and_side(g, on=False)
            self.assertIsNone(got, g)
            self.assertTrue(str(m.get("why")).startswith("ink_owned_by:["), (g, m))       # the claim's stroke list read as a family

    def test_on_the_hanging_block_is_a_whole_rest(self):
        for g in self.LOST:
            got, m = _line_and_side(g, on=True)
            self.assertIsNotNone(got, (g, m))
            self.assertEqual(got.reason, "rest_hangs_from_own_line", g)
            self.assertEqual(m["side"], "hangs", g)

    @mock.patch.dict(os.environ, {"OMR_SMALL_PRINT_RULES": "0"})
    def test_never_ink_another_reader_owns(self):
        """Flute 284 (a dynamic) and a Brahms block an arc owns: both blocks HANG, and both stay refused with the flag on."""
        for g in ("glyph/9/0/0/10/8", "glyph/4/1/4/7/0"):
            got, m = _line_and_side(g, on=True, family_from_run=True)
            self.assertIsNone(got, g)
            self.assertEqual(m.get("why"), "ink_owned_by:" + FX["ink"][g]["run_family"], g)
            self.assertEqual(m.get("side"), "hangs", g)

    def test_never_another_owners_claim(self):
        """Only the page-box rest claim's owner becomes its family; a head, arc or clef claim keeps today's family exactly."""
        for owner, row in FX["claims"].items():
            with _on(False):
                off = R.page_claim_family(row["detail"], row["value"])
            with _on(True):
                on = R.page_claim_family(row["detail"], row["value"])
            if owner in R.REST_CLAIM_OWNERS:
                self.assertEqual(on, owner)
                self.assertNotIn("rest", off)
            else:
                self.assertEqual(on, off, owner)
                self.assertNotIn("rest", on, owner)

    def test_never_a_half_rest(self):
        """Real half rests (2.531's Mozart blocks, the kind OUR look at the print): they sit, and are read as half rests whatever the flag."""
        for r in HALF_ROWS:
            p = r["page_stroke"]
            b = p["bbox_page_px"]
            v = BS.StrokeView(ordinal=p["ordinal"], kind=p["kind"], box=(b[0], b[1], b[2] - b[0], b[3] - b[1]), length=0.0, thickness=0.0,
                              sagitta=None, angle=0.0, touches=(), space_px=p["staff_space_local_px"], ends=tuple(p["ends"]),
                              end_steps=tuple(p["end_steps_from_top"]))
            self.assertEqual(R.rest_line_and_side(v)["side"], "sits", r["subject"])


# ── steps (b) and (c): EXPORT -- the resting player's whole bar, in its own voice, from beat 1; one block seen twice is one rest ───

class _Rec:
    """The rows EXPORT read for the bar's rests on the real run (`Q.DURATION`, `Q.EMPTY_BAR_WHOLE_REST`, `Q.GLYPH_STROKES`)."""

    def __init__(self, rows, duration=None):
        self.rows, self.duration = rows, duration or {}

    def verdict(self, q, key):
        if q == Q.DURATION:
            return self.duration.get(key, (self.rows.get(key) or {}).get("duration"))
        if q == Q.EMPTY_BAR_WHOLE_REST:
            return (self.rows.get(key) or {}).get("empty")
        return None

    def obs(self, q, key):
        return (self.rows.get(key) or {}).get("strokes") or [] if q == Q.GLYPH_STROKES else []


def _own_voice(name: str, on: bool, staff_name=None, duration=None, events=None):
    b = FX["bars"][name]
    ev = [dict(e) for e in (events or b["events"])]
    run = types.SimpleNamespace(name=staff_name or b["staff_name"], kind_from_part=None)
    counters = collections.Counter()
    with _on(on):
        out = E._own_voice_from_written_events(_Rec(b["rows"], duration), ev, b["judged"], counters, b["divisions"], run=run)
    return ev, out, counters


def _whole_bar_voice(streams):
    lone = [s for s in streams if len(s) == 1 and s[0].get("kind") == "rest"]
    return lone[0][0] if lone else None


class RestingPlayersWholeBar(unittest.TestCase):

    def test_off_the_rest_stays_in_the_notes_line(self):
        for name in ("flute_167", "oboe_268", "oboe_33"):
            ev, (ev2, streams), _ = _own_voice(name, on=False)
            self.assertIsNone(streams, name)

    def test_on_the_rest_is_the_other_players_whole_bar(self):
        for name in ("flute_167", "oboe_268", "oboe_33"):
            b = FX["bars"][name]
            ev, (ev2, streams), counters = _own_voice(name, on=True)
            self.assertIsNotNone(streams, name)
            rest = _whole_bar_voice(streams)
            self.assertIsNotNone(rest, name)
            self.assertTrue(rest["rest"]["measure_rest"], name)
            want = E._bar_quarters(b["judged"])
            self.assertEqual(rest["duration_beats"], want, name)                 # the bar, sized to the meter -- not 4 quarters of its glyph
            notes = [s for s in streams if s is not None and not (len(s) == 1 and s[0] is rest)][0]
            self.assertTrue(all(not (e.get("kind") == "rest" and (e.get("rest") or {}).get("class") == "restWhole") for e in notes), name)
            self.assertEqual(counters["resting_players_whole_bars"], 1, name)

    def test_one_block_seen_twice_is_one_rest(self):
        """Flute 167: the box's rest and the 2.600 search read the same page stroke; one rest is written, the search's reading counted."""
        b = FX["bars"]["flute_167"]
        boxed = [e for e in b["events"] if (e.get("rest") or {}).get("class") == "restWhole" and not (e.get("rest") or {}).get("other_players_whole_rest")]
        found = [e for e in b["events"] if (e.get("rest") or {}).get("other_players_whole_rest")]
        self.assertEqual((len(boxed), len(found)), (1, 1))
        rec = _Rec(b["rows"])
        self.assertTrue(E._rest_block_strokes(rec, boxed[0]) & E._rest_block_strokes(rec, found[0]))      # the same ink
        ev, (ev2, streams), counters = _own_voice("flute_167", on=True)
        whole = [e for e in ev2 if (e.get("rest") or {}).get("class") == "restWhole"]
        self.assertEqual(len(whole), 1)
        self.assertEqual(whole[0]["rest"]["glyph"], boxed[0]["rest"]["glyph"])
        self.assertEqual(counters["resting_players_whole_bar_one_block_seen_twice"], 1)
        self.assertEqual(counters["other_players_whole_rests_not_given_a_voice"], 1)

    def test_never_two_different_blocks(self):
        """The same bar with the search's reading pointed at another stroke: two blocks, not this rule's to choose -- nothing changes."""
        b = FX["bars"]["flute_167"]
        rows = json.loads(json.dumps(b["rows"]))
        rows["cell/5/1/0/9"]["empty"]["detail"]["page_stroke"] = -7
        ev = [dict(e) for e in b["events"]]
        with _on(True):
            ev2, streams = E._resting_players_whole_bar(_Rec(rows), ev, b["judged"], collections.Counter(), b["divisions"])
        self.assertIsNone(streams)
        self.assertIs(ev2, ev)

    def test_never_a_rest_another_reader_owns_or_none_read(self):
        """Flute 284 (the block's ink a dynamic's) and Flute 160 (boxed as a quarter rest): the notes' line holds its own quarter rest and no
        whole rest was read -- the bar stays exactly as today."""
        for name in ("flute_284", "flute_160"):
            for on in (False, True):
                ev, (ev2, streams), _ = _own_voice(name, on=on)
                self.assertIsNone(streams, (name, on))
                self.assertEqual(ev2, ev, (name, on))

    def test_never_a_half_rest(self):
        """The rest of Oboe 268 read as a half rest by its ink (`rest_sits_on_its_line`, 2.531): not the other player's whole bar."""
        g = next(e["rest"]["glyph"] for e in FX["bars"]["oboe_268"]["events"] if (e.get("rest") or {}).get("class") == "restWhole")
        ev, (ev2, streams), _ = _own_voice("oboe_268", on=True, duration={g: {"outcome": "decided", "reason": "rest_sits_on_its_line"}})
        self.assertIsNone(streams)

    def test_never_a_one_player_staff(self):
        """Oboe 268's real marks under a timpani staff's name (OURS: the name substituted; Sean 2026-11-19 one player per timpani staff)."""
        ev, (ev2, streams), counters = _own_voice("oboe_268", on=True, staff_name="Timpani")
        self.assertIsNone(streams)
        self.assertEqual(counters["resting_players_whole_bar_refused_one_player_staff"], 1)

    def test_never_notes_already_two_voices(self):
        """2.257's guard kept: Oboe 268's real bar with one note's stem turned down (OURS: a derived case) -- the notes are two players already."""
        evs = [dict(e) for e in FX["bars"]["oboe_268"]["events"]]
        first = next(e for e in evs if e.get("kind") == "chord" and e.get("stem_direction") == "up")
        first["stem_direction"] = "down"
        ev, (ev2, streams), counters = _own_voice("oboe_268", on=True, events=evs)
        self.assertIsNone(streams)
        self.assertEqual(counters["resting_players_whole_bar_refused_notes_two_voices"], 1)

    def test_flag_deny_list(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(R.resting_players_whole_bar_enabled())
        for off in ("0", "false", "no", "off", " OFF "):
            with mock.patch.dict(os.environ, {FLAG: off}):
                self.assertFalse(R.resting_players_whole_bar_enabled(), off)
        for on in ("1", "true", "yes", "on", "ON", "", "2"):
            with mock.patch.dict(os.environ, {FLAG: on}):
                self.assertTrue(R.resting_players_whole_bar_enabled(), on)


if __name__ == "__main__":
    unittest.main()
