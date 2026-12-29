"""ROADMAP 2.378 stage 6a -- ONE LEDGER AT GATHER AND ONE DRIVER FOR THE PAGE-WIDE CLAIMS (`page_pass.py`, `page_ledger.GatherLedger`; flag `OMR_GATHER_LEDGER`, default ON since 2026-12-02).

Sean (2026-12-01): "what we need is the ability to have everything access the information and read it and then be able to move them around to see which order they
should be in". The cause: the order the page-wide readers ran in was the order of call lines in `gather.gather()`; the written list only described it.

What each test pins, and how it is made to FAIL (CLAUDE rule 7):
  * the driver's default plan IS `gather.gather()`'s call order, flag OFF and flag ON (`OMR_HEADER_OWN_INK`) -- from a real run of `gather()` with every reader replaced by a recorder (stage 6j: no source is read); a planted swap in
    the plan is caught by the same comparison, and so is a changed argument or a dropped step;
  * an order that runs a step before something it needs is REFUSED with both names (a key object before the key claim; a find read before it ran; an ask the written list
    does not have); the written list's own gaps stay accepted;
  * `run_page_pass` makes the calls in the plan's order, leaves the early steps to their own call line unless asked, and fills the ledger only with the flag ON;
  * the ledger is append-only (a later claimant never edits an earlier entry), a staff line / barline label is never an owner, `left` leaves out what an earlier claimant
    holds and keeps what a sharing claimant holds;
  * REAL (slow): Brahms tile 17 -- page stroke 4151 (`tools/omr/tests/data/claim_order_settle_2378_inputs.json.gz`), a carved barline rule -- is in the ledger as held by the
    barline, and is NOT when the barline's rows are left out (the planted fault).
"""
from __future__ import annotations

import json
import pathlib
import types

import numpy as np
import pytest

from tools.omr.staged import claim_order as CO
from tools.omr.staged import header_ink as HI
from tools.omr.staged import page_ledger as PL
from tools.omr.staged import page_pass as PP


@pytest.fixture(autouse=True)
def _bracket_own_ink_off(monkeypatch):
    """ROADMAP 2.378 stage 6c went default ON 2026-12-06; this file pins the written-list (OFF) world its saved baseline was made under."""
    monkeypatch.setenv("OMR_BRACKET_OWN_INK", "0")

DATA = pathlib.Path(__file__).with_name("data_structure_layer_2_378_s4b.npz")


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    monkeypatch.delenv(CO.ENV_ORDER, raising=False)
    for k in (PP.ENV, HI.ENV):
        monkeypatch.setenv(k, "0")             # 2.378 landing: the default is ON since 2026-12-02; this test asserts the OFF arm (the tests that want ON set it)


#: the early steps `gather()` calls THROUGH the driver (stage 6g); the barline claim stays a direct call
EARLY_DRIVEN = ("gather_system_arcs", "gather_arc_claim", "gather_wedge_boxes", "gather_hairpin_claim")


def _recorded_gather(monkeypatch, *, ledger: bool, early: bool = False, own_ink: bool = False, planted=None):
    """The readers `gather.gather()` calls on one page, with the arguments they were handed, in the order they were called: a REAL run of `gather()` with every `gather_*` reader of
    the staged package replaced by a recorder (it returns a fresh stand-in object and files nothing). Each argument is named by where it came from (`pws`, `cells`, `log`, the reader
    whose return it is, or its value for a plain one), so the same objects in the same places compare equal across runs. `ledger` / `early` / `own_ink` set `OMR_GATHER_LEDGER`,
    `OMR_GATHER_LEDGER_EARLY` and `OMR_HEADER_OWN_INK`; `planted` = `{reader: replacement}` swapped into `page_pass.CALLS` for the run (the control that can fail)."""
    import importlib
    import pkgutil
    from unittest import mock
    import tools.omr.staged as SP
    from tools.omr.staged import gather as G
    from tools.omr.staged.record import Log
    monkeypatch.setenv(PP.ENV, "1" if ledger else "0")
    monkeypatch.setenv(PP.ENV_EARLY, "1" if early else "0")
    monkeypatch.setenv(HI.ENV, "1" if own_ink else "0")
    calls, names, keep = [], {}, []

    def label(x):
        if x is None or isinstance(x, (bool, int, float, str)):
            return repr(x)
        if id(x) not in names:
            names[id(x)] = "obj%d:%s" % (len(names), type(x).__name__)
        return names[id(x)]

    def recorder(name):
        def f(*a, **k):
            calls.append((name, tuple(label(v) for v in a), tuple(sorted((kk, label(v)) for kk, v in k.items()))))
            ret = mock.MagicMock(name=name)
            keep.append(ret)
            names[id(ret)] = "ret:" + name
            return ret
        return f
    patches = []
    for mi in [None] + [m for m in pkgutil.iter_modules(SP.__path__) if not m.ispkg and m.name not in ("check", "flow_map", "wiring", "reach")]:
        try:
            m = G if mi is None else importlib.import_module("tools.omr.staged." + mi.name)
        except Exception:                                          # a module that does not import here is not one gather() calls
            continue
        for n, v in list(vars(m).items()):
            if (n.startswith("gather_") or n == "file_one_claims") and callable(v) and getattr(v, "__module__", None) == m.__name__:
                patches.append(mock.patch.object(m, n, recorder(n)))
    if planted:
        patches.append(mock.patch.dict(PP.CALLS, planted))
    for p in patches:
        p.start()
    try:
        pws, cells, log = mock.MagicMock(name="pws"), [mock.MagicMock(name="cell")], Log()
        keep.extend([pws, cells, log])
        names[id(pws)], names[id(cells)], names[id(log)] = "pws", "cells", "log"
        G.gather([(pws, cells)], log=log)
    finally:
        for p in reversed(patches):
            p.stop()
    return calls


def _gather_order(monkeypatch, own_ink: bool):
    """The page-pass steps in the order `gather.gather()`'s own call lines make them (a real run, `OMR_GATHER_LEDGER` OFF), the early ones left out."""
    want = set(PP.CALLS) - set(PP.EARLY)
    return [c[0] for c in _recorded_gather(monkeypatch, ledger=False, own_ink=own_ink) if c[0] in want]


def _driver_order(own_ink: bool, monkeypatch):
    if own_ink:
        monkeypatch.setenv(HI.ENV, "1")
    return [s for s in PP.plan() if s not in PP.EARLY]


# ───────────── the driver's order is the call lines' order ─────────────

class TestTheDriversPlanIsTheCallOrder:
    def test_default_plan_equals_the_call_lines_flag_off(self, monkeypatch):
        assert _driver_order(False, monkeypatch) == _gather_order(monkeypatch, False)

    def test_plan_equals_the_call_lines_with_the_header_flag_on(self, monkeypatch):
        got = _driver_order(True, monkeypatch)
        assert got == _gather_order(monkeypatch, True)
        assert got.index("gather_clef_pagewide") < got.index("gather_key_object") < got.index("gather_meter_object")          # clef, key, then the time signature

    def test_the_comparison_fails_on_a_planted_swap(self, monkeypatch):
        seq = _driver_order(False, monkeypatch)
        i, j = seq.index("gather_claimed_register"), seq.index("gather_key_signature_claim")
        seq[i], seq[j] = seq[j], seq[i]
        assert seq != _gather_order(monkeypatch, False)                            # the assertion above can fail

    def test_every_claim_reader_is_on_the_driver(self):
        for c in CO.CLAIM_ORDER:                                                   # stage 6g: the arc and hairpin claims are on the driver too (as early steps); nothing is "left off"
            if c.reader in (CO.SETTLE, ""):
                continue
            assert c.reader in PP.CALLS or c.reader in PP.AFTER_THE_PASS, c.name      # 2.687 r5: or a claim gather() files after the pass (below)
            if c.reads:
                assert c.reads in PP.CALLS, (c.name, c.reads)                     # and the read each claim stands on (the slur trace, the wedge read)

    def test_a_claim_after_the_pass_is_one_the_replay_re_runs_there(self):
        """ROADMAP 2.687 round 5: a claim reader off the driver is one `gather()` calls after the pass (the replay's POST_PASS, pinned to the
        call lines), never one left off. Fails when `AFTER_THE_PASS` names a reader the replay does not re-run after the pass, or one that
        is also a step of the pass."""
        from tools.omr.staged import claim_order_replay as COR
        assert set(PP.AFTER_THE_PASS) <= set(COR.POST_PASS)
        assert not set(PP.AFTER_THE_PASS) & set(PP.CALLS)
        assert all(any(c.reader == r for c in CO.CLAIM_ORDER) for r in PP.AFTER_THE_PASS)

    def test_finds_stand_where_the_call_lines_have_them(self, monkeypatch):
        seq = _driver_order(False, monkeypatch)
        assert seq[:5] == ["gather_clef_seed", "gather_key_signature", "gather_meter", "gather_meter_at_bars", "gather_meter_ocr_at_bars"]
        k = seq.index("gather_page_claims")
        assert seq[k - 2:k] == ["gather_margin_labels", "gather_direction_words"]

    def test_an_order_file_is_taken_literally(self, monkeypatch, tmp_path):
        names = list(CO.NAMES)
        names.remove("hairpin")
        names.insert(names.index("meter_object"), "hairpin")                      # a claimant that is not on the pass: the pass does not change
        f = tmp_path / "o.json"
        f.write_text(json.dumps(names))
        monkeypatch.setenv(CO.ENV_ORDER, str(f))
        monkeypatch.setenv("OMR_SLASH_READ_IN_ORDER_BY_INK", "0")                 # ROADMAP 2.623 r6: this file is the default written order
        assert PP.plan() == PP.plan(PP.written_names())
        # with the slash read in his order the same file runs the slash before the heads it needs: refused, never run silently
        monkeypatch.setenv("OMR_SLASH_READ_IN_ORDER_BY_INK", "1")
        with pytest.raises(PP.OrderRefused):
            PP.plan()


class TestTheDriversCallsAreTheCallLines:
    """The driver's calls are the call lines' calls, by BEHAVIOUR: one real run of `gather.gather()` with the driver OFF (the call lines in the `else`) and one with it ON make the same
    reader calls, with the same objects in the same places, in the same order -- for each header flag and with the early steps on their own lines and through the driver. And each
    call is bound against the real function's signature."""

    @staticmethod
    def _by_step(calls):
        out = {}
        for c in calls:
            out.setdefault(c[0], []).append(c)
        return out

    def test_the_driver_makes_the_call_lines_calls_with_the_same_arguments(self, monkeypatch):
        for own in (False, True):
            off = _recorded_gather(monkeypatch, ledger=False, own_ink=own)
            for early in (False, True):
                on = _recorded_gather(monkeypatch, ledger=True, early=early, own_ink=own)
                assert on == off, (own, early, [(a, b) for a, b in zip(on, off) if a != b][:1])
        assert {c[0] for c in off} >= set(PP.CALLS)                                  # positive control: every step the driver lists was reached by the run

    def test_no_reader_is_called_only_on_the_old_call_lines(self, monkeypatch):
        """ROADMAP 2.707 round 2 (the fault shared landing run 14 found): a reader added to the `else` call lines alone is run by no default gather. Every reader the call lines make with
        the driver OFF is made with it ON, for both header orders, and names itself when it is not."""
        for own in (False, True):
            off = {c[0] for c in _recorded_gather(monkeypatch, ledger=False, own_ink=own)}
            on = {c[0] for c in _recorded_gather(monkeypatch, ledger=True, early=True, own_ink=own)}
            assert not off - on, "on the old call lines only, so no default gather runs it (add it to page_pass.CALLS and claim_order.CLAIM_ORDER): %s" % sorted(off - on)

    def test_every_call_the_driver_lists_has_a_place_in_the_plan(self, monkeypatch):
        """ROADMAP 2.707 round 2: an entry in `CALLS` with no claimant in `CLAIM_ORDER` and no `FIND_PLACE` is never run, and nothing else says so."""
        monkeypatch.setenv("OMR_BRACKET_OWN_INK", "1")                               # the bracket's own step is in the plan only with its flag ON (the default)
        assert not set(PP.CALLS) - set(PP.plan())

    def test_the_check_fails_when_an_argument_is_planted_wrong(self, monkeypatch):
        off = _recorded_gather(monkeypatch, ledger=False)
        wrong = _recorded_gather(monkeypatch, ledger=True, planted={"gather_page_stems": lambda c: PP._m("page_stems", "gather_page_stems")(
            c.log, c.pws, c.cells, c.local, c.detections, c.page_map, c.one_heads, progress=c.progress)})
        assert wrong != off                                                          # a changed argument list is not the call line's

    def test_the_check_fails_when_a_step_is_dropped_from_the_driver(self, monkeypatch):
        off = _recorded_gather(monkeypatch, ledger=False)
        dropped = _recorded_gather(monkeypatch, ledger=True, planted={"gather_page_beams": lambda c: None})
        assert dropped != off and not any(c[0] == "gather_page_beams" for c in dropped)

    def test_each_call_binds_to_the_real_function(self, monkeypatch):
        import inspect
        got = {}

        def rec(name):
            def f(*a, **k):
                got[name] = (a, k)
            return f
        ctx = PP.Ctx(log="L", pws="P", cells=[], local={}, detections={}, stroke_cells="S", dossier="D", sources={"x": "y"}, roster="R", work_id="W", pdf_path="F",
                     page_map="M", one_heads="H")
        monkeypatch.setattr(PP, "_g", lambda n: rec(n))
        monkeypatch.setattr(PP, "_m", lambda mod, fn: rec(fn))
        from tools.omr.staged import gather as G
        import importlib
        mods = {"gather_page_claim_names": "page_claim_names", "gather_page_claim_boxes": "page_claim_names", "gather_page_tremolo": "page_tremolo",
                "gather_page_accidental_ink": "page_accidental_ink", "gather_not_a_note_first": "not_a_note_first", "file_one_claims": "page_heads", "gather_page_stems": "page_stems", "gather_page_beams": "page_beams", "gather_beam_ink": "beam_ink",
                "gather_page_arcs": "page_arcs", "gather_system_arcs": "arcs_system", "gather_bracket_claim": "bracket_ink",
                "gather_note_marks": "note_mark_ink"}
        for step, call in PP.CALLS.items():
            call(ctx)
            real = getattr(G, step) if step not in mods else getattr(importlib.import_module("tools.omr.staged." + mods[step]), step)
            a, k = got[step]
            inspect.signature(real).bind(*a, **k)                                                  # raises TypeError on a wrong shape
        assert set(got) == set(PP.CALLS)


# ───────────── refusals ─────────────

class TestAnOrderThatBreaksANeedIsRefusedNamingBoth:
    def _moved(self, name, before=None, after=None):
        names = PP.written_names()
        names.remove(name)
        i = names.index(before) if before else names.index(after) + 1
        names.insert(i, name)
        return names

    def test_the_key_object_before_the_key_claim(self):
        with pytest.raises(PP.OrderRefused) as e:
            PP.plan(self._moved("key_object", before="key_claim"))
        assert "gather_key_object" in str(e.value) and "gather_key_signature_claim" in str(e.value) and "needs" in str(e.value)

    def test_the_column_before_the_clef(self):
        with pytest.raises(PP.OrderRefused) as e:
            PP.plan(self._moved("column", before="clef"))
        assert "gather_claimed_register" in str(e.value) and "gather_clef_pagewide" in str(e.value)

    def test_a_find_read_before_it_ran(self):
        bad = ["gather_meter_object", "gather_meter", "gather_meter_at_bars", "gather_meter_ocr_at_bars"]
        got = PP.violations(bad)
        assert [(s, n) for s, n, k, _w in got if k == "hard"] == [("gather_meter_object", f) for f in bad[1:]]
        with pytest.raises(PP.OrderRefused) as e:
            PP._check(bad, [])
        assert "gather_meter_object" in str(e.value) and "gather_meter" in str(e.value)

    def test_an_ask_the_written_list_does_not_have(self):
        with pytest.raises(PP.OrderRefused) as e:                                  # the key object asks the time signature's claim: it must stay after it
            PP.plan(self._moved("meter_object", after="key_object"))
        assert "gather_meter_object" in str(e.value) and "does not have this gap" in str(e.value)

    def test_the_written_lists_own_gaps_stay_accepted(self):
        assert PP.plan(PP.written_names())                                         # the clef asks claims filed after it (accepted gap): not refused
        assert any(k == "ask" for _s, _n, k, _w in PP.violations(PP.plan()))

    def test_the_word_and_the_bracket_cannot_be_split(self):
        names = PP.written_names()
        names.remove("bracket")
        names.insert(names.index("tremolo") + 1, "bracket")                        # tremolo (its own reader) between the word and the bracket
        with pytest.raises(PP.OrderRefused) as e:
            PP.plan(names)
        assert "word" in str(e.value) and "bracket" in str(e.value)

    def test_an_unknown_name_is_refused(self):
        with pytest.raises(PP.OrderRefused):
            PP.plan(["nonsense"])


# ───────────── stage 6g: the four early readers are on the driver, in their own places ─────────────

class TestTheEarlyStepsAreOnTheDriverInTheirOwnPlaces:
    """ROADMAP 2.378 stage 6g (flag `OMR_GATHER_LEDGER_EARLY`, default ON since 2026-12-04). The slur trace, the arc claim, the wedge read and the hairpin claim are listed on the driver; `gather()` calls
    them through it on their existing lines. Rule: every reader on the page-wide pass is called from the one list, in the list's order. NEVER a call moved across the arc erase or across
    the direction words."""
    STEPS = ("gather_barline_claim",) + EARLY_DRIVEN

    def _gather_early(self, monkeypatch):
        return [c[0] for c in _recorded_gather(monkeypatch, ledger=False) if c[0] in self.STEPS]

    def test_the_list_names_the_four_and_puts_them_in_the_call_lines_order(self, monkeypatch):
        assert set(EARLY_DRIVEN) <= set(PP.EARLY) <= set(PP.CALLS)
        got = [s for s in PP.plan() if s in self.STEPS]
        assert got == self._gather_early(monkeypatch) == ["gather_barline_claim", "gather_system_arcs", "gather_arc_claim", "gather_wedge_boxes", "gather_hairpin_claim"]

    def test_the_comparison_fails_on_a_planted_swap(self, monkeypatch):
        got = [s for s in PP.plan() if s in self.STEPS]
        i, j = got.index("gather_wedge_boxes"), got.index("gather_hairpin_claim")
        got[i], got[j] = got[j], got[i]                                            # the hairpin claim before the wedge read
        assert got != self._gather_early(monkeypatch)

    def test_the_wedge_read_stands_between_the_dynamic_letters_and_the_direction_words(self, monkeypatch):
        seq = PP.plan()
        assert seq.index("gather_wedge_boxes") < seq.index("gather_direction_words")
        for early in (False, True):                                                # a real run of `gather()`, the early steps on their own lines and through the driver
            names = [c[0] for c in _recorded_gather(monkeypatch, ledger=True, early=early)]
            assert names.index("gather_dynamic_letters") < names.index("gather_wedge_boxes") < names.index("gather_direction_words")

    def test_the_hairpin_claim_before_the_wedge_read_is_refused_naming_both(self):
        with pytest.raises(PP.OrderRefused) as e:
            PP._check(["gather_hairpin_claim", "gather_wedge_boxes"], [])
        assert "gather_hairpin_claim" in str(e.value) and "gather_wedge_boxes" in str(e.value)

    def test_the_arc_claim_before_the_trace_is_refused_naming_both(self):
        with pytest.raises(PP.OrderRefused) as e:
            PP._check(["gather_arc_claim", "gather_system_arcs"], [])
        assert "gather_arc_claim" in str(e.value) and "gather_system_arcs" in str(e.value)

    def test_the_wedge_read_after_the_direction_words_is_refused(self):
        with pytest.raises(PP.OrderRefused) as e:
            PP._check(["gather_direction_words", "gather_wedge_boxes"], [])
        assert "gather_direction_words" in str(e.value) and "gather_wedge_boxes" in str(e.value)
        names = PP.written_names()
        names.remove("hairpin")
        names.insert(names.index("word") + 1, "hairpin")                           # a written order that files the hairpin after the words puts its read after them too
        with pytest.raises(PP.OrderRefused):
            PP.plan(names)

    def test_the_written_order_is_accepted(self):
        assert PP.plan(PP.written_names())

    def test_each_early_step_passes_what_its_call_line_passes_and_gather_keeps_its_off_line(self, monkeypatch):
        off = _recorded_gather(monkeypatch, ledger=True, early=False)
        on = _recorded_gather(monkeypatch, ledger=True, early=True)
        for step in EARLY_DRIVEN:
            assert [c for c in off if c[0] == step], "the OFF call line of %s is gone from gather.gather()" % step
            assert [c for c in on if c[0] == step] == [c for c in off if c[0] == step], step      # called once through the driver, with what the call line passes
        assert on == off

    def test_the_driver_call_stands_where_the_off_call_does(self, monkeypatch):
        """Through the driver or on its own line, every reader is called in the same place of the whole run: no reader is moved across the arc erase or the direction words (each early
        step has the same neighbours before and after it)."""
        off = [c[0] for c in _recorded_gather(monkeypatch, ledger=True, early=False)]
        on = [c[0] for c in _recorded_gather(monkeypatch, ledger=True, early=True)]
        assert on == off
        for step in EARLY_DRIVEN:
            i = on.index(step)
            assert on[i - 1:i + 2] == off[i - 1:i + 2]

    def test_the_flag_defaults_on(self, monkeypatch):
        monkeypatch.delenv(PP.ENV_EARLY, raising=False)
        assert PP.early_enabled() is True
        for v in ("1", "true", "on", "yes"):
            monkeypatch.setenv(PP.ENV_EARLY, v)
            assert PP.early_enabled() is True
        for v in ("", "0", "off", "no", "false"):
            monkeypatch.setenv(PP.ENV_EARLY, v)
            assert PP.early_enabled() is False


class TestRunEarlyMakesTheCallAndFilesTheClaimOnTheLedger:
    class _Log:
        def __init__(self):
            self.rows_now = []

        def rows(self, *a, **k):
            return list(self.rows_now)

    def _fake(self, monkeypatch, log):
        calls = []

        def trace(c):
            calls.append("trace")
            return {"curves": 3}

        def arc(c):
            calls.append(("arc", c.arcs_summary))
            log.rows_now.append(types.SimpleNamespace(id="obs:7", value=[0, 1], reader="cv_arc_claim", detail=dict(owner="arc", unit="page_ink", standing="READ", page_strokes=[0, 1])))

        fake = dict(PP.CALLS)
        fake["gather_system_arcs"], fake["gather_arc_claim"] = trace, arc
        monkeypatch.setattr(PP, "CALLS", fake)
        monkeypatch.setattr(PP, "ledger_enabled", lambda: True)
        monkeypatch.setattr(HI, "after", lambda log, pws, name: calls.append("after:" + name))
        return calls

    def _ctx(self, log):
        pm = types.SimpleNamespace(strokes=[None] * 4, structure=None)
        return PP.Ctx(log=log, pws=types.SimpleNamespace(page=types.SimpleNamespace(page_index=0)), cells=[], local={}, detections={}, page_map=pm)

    def test_the_trace_result_reaches_the_claim_and_the_arc_claim_is_on_the_ledger(self, monkeypatch):
        log = self._Log()
        calls = self._fake(monkeypatch, log)
        ctx = self._ctx(log)
        PP.run_early(ctx, "gather_system_arcs")
        PP.run_early(ctx, "gather_arc_claim")
        assert calls == ["trace", "after:gather_system_arcs", ("arc", {"curves": 3}), "after:gather_arc_claim"]
        led = getattr(ctx.pws, PP.LEDGER_ATTR)
        assert led.held_by(0) == "arc" and led.held_by(1) == "arc" and led.held_by(2) is None
        assert "gather_arc_claim" in led.steps

    def test_the_pass_that_follows_carries_the_same_ledger_so_the_header_and_word_steps_find_the_arc_claim(self, monkeypatch):
        log = self._Log()
        calls = self._fake(monkeypatch, log)
        ctx = self._ctx(log)
        PP.run_early(ctx, "gather_system_arcs")
        PP.run_early(ctx, "gather_arc_claim")
        early = getattr(ctx.pws, PP.LEDGER_ATTR)
        seen = {}
        fake = {k: (lambda c: None) for k in PP.CALLS}
        fake["gather_clef_pagewide"] = lambda c: seen.setdefault("held", getattr(c.pws, PP.LEDGER_ATTR).held_by(0))
        monkeypatch.setattr(PP, "CALLS", fake)
        res = PP.run_page_pass(ctx)
        assert res.ledger is early and seen["held"] == "arc"                      # the arc claim is held when the clef (header) step runs
        assert "gather_arc_claim" not in res.called                                # not called twice

    def test_a_second_log_never_inherits_the_first_ledger(self, monkeypatch):
        log, log2 = self._Log(), self._Log()
        self._fake(monkeypatch, log)
        ctx = self._ctx(log)
        PP.run_early(ctx, "gather_arc_claim")
        ctx2 = PP.Ctx(log=log2, pws=ctx.pws, cells=[], local={}, detections={}, page_map=ctx.page_map)
        first = getattr(ctx.pws, PP.LEDGER_ATTR)
        second = PP._ledger_of(ctx2)
        assert second is not first and second._log_of_pass is log2

    def test_without_the_ledger_flag_the_call_is_made_and_no_ledger_exists(self, monkeypatch):
        log = self._Log()
        calls = self._fake(monkeypatch, log)
        monkeypatch.setattr(PP, "ledger_enabled", lambda: False)
        ctx = self._ctx(log)
        PP.run_early(ctx, "gather_system_arcs")
        assert calls[0] == "trace" and getattr(ctx.pws, PP.LEDGER_ATTR, None) is None

    def test_a_step_that_is_not_early_is_refused(self):
        with pytest.raises(PP.OrderRefused):
            PP.run_early(self._ctx(self._Log()), "gather_page_claims")


# ───────────── the driver makes the calls ─────────────

class TestTheDriverMakesTheCallsInTheOrderGiven:
    def _fake(self, monkeypatch):
        calls = []
        fake = {s: (lambda c, s=s: calls.append(s)) for s in PP.CALLS}
        monkeypatch.setattr(PP, "CALLS", fake)
        monkeypatch.setattr(HI, "after", lambda log, pws, name: calls.append("after:" + name))
        return calls

    def _ctx(self, page_map=None):
        return PP.Ctx(log=None, pws=types.SimpleNamespace(page=types.SimpleNamespace(page_index=0)), cells=[], local={}, detections={}, page_map=page_map)

    def test_calls_follow_the_plan_early_steps_left_to_their_own_line(self, monkeypatch):
        calls = self._fake(monkeypatch)
        res = PP.run_page_pass(self._ctx())
        steps = [c for c in calls if not c.startswith("after:")]
        assert steps == [s for s in PP.plan() if s not in PP.EARLY] == res.called
        assert calls[calls.index("gather_clef_pagewide") + 1] == "after:gather_clef_pagewide"    # the header hook follows each step
        assert res.ledger is None

    def test_the_replay_runs_the_early_step_in_its_place_and_only_the_steps_it_asks_for(self, monkeypatch):
        calls = self._fake(monkeypatch)
        only = set(PP.REPLAYABLE)
        res = PP.run_page_pass(self._ctx(), only=only, early=True)
        assert res.called == [s for s in PP.plan() if s in only] and res.called[0] == "gather_barline_claim"

    def test_a_moved_order_is_called_moved(self, monkeypatch):
        calls = self._fake(monkeypatch)
        monkeypatch.setenv("OMR_SLASH_READ_IN_ORDER_BY_INK", "1")                 # ROADMAP 2.623 r6: with the slash in his order it needs the heads first
        names = PP.written_names()
        names.remove("tremolo")
        names.insert(names.index("word"), "tremolo")
        with pytest.raises(PP.OrderRefused):
            PP.run_page_pass(self._ctx(), names)
        monkeypatch.setenv("OMR_SLASH_READ_IN_ORDER_BY_INK", "0")                 # the old order: the tremolo reader needs the stems and the head boxes only
        names = PP.written_names()
        names.remove("tremolo")
        names.insert(names.index("word"), "tremolo")                               # a legal move: the tremolo reader needs the stems and the head boxes, no claim row
        res = PP.run_page_pass(self._ctx(), names)
        assert res.called.index("gather_page_tremolo") < res.called.index("gather_page_claims")
        assert res.called != [s for s in PP.plan(PP.written_names()) if s not in PP.EARLY]

    def test_with_the_flag_on_and_no_page_map_there_is_no_ledger_and_it_says_so(self, monkeypatch):
        self._fake(monkeypatch)
        monkeypatch.setenv(PP.ENV, "1")
        res = PP.run_page_pass(self._ctx(None))
        assert res.ledger is None and "no page map" in res.note

    def test_the_flag_defaults_on_and_an_explicit_off_disables(self, monkeypatch):
        monkeypatch.delenv(PP.ENV, raising=False)
        assert PP.ledger_enabled() is True                       # 2.378 landing: default ON since 2026-12-02
        for v in ("", "0", "false", "off", "no"):
            monkeypatch.setenv(PP.ENV, v)
            assert PP.ledger_enabled() is False
        monkeypatch.setenv(PP.ENV, "1")
        assert PP.ledger_enabled() is True


# ───────────── the ledger, on real pixels (Brahms p8, the sliver on the barline's edge; stage 4b's fixture) ─────────────

def _page_map(case="p8_sliver"):
    z = np.load(DATA)
    meta = json.loads(str(z["meta"]))[case]
    x0, y0, x1, y1 = meta["rect"]
    h, w = y1 - y0, x1 - x0
    H, W = y1 + 5, x1 + 5
    canvas = np.full((H, W), 255, np.uint8)
    ink = np.unpackbits(z["%s/canvas" % case])[: h * w].reshape(h, w).astype(bool)
    canvas[y0:y1, x0:x1][ink] = 0
    bits = np.zeros((H, W), np.uint8)
    bits[y0:y1, x0:x1] = z["%s/bits" % case]
    masks = []
    for m in meta["masks"]:
        mh, mw = m["shape"]
        arr = np.unpackbits(z["%s/mask_%d" % (case, m["ordinal"])])[: mh * mw].reshape(mh, mw).astype(bool)
        masks.append((arr, m["mx"], m["my"]))
    from tools.omr.staged import page_strokes as PS
    rules = [dict(rows_y=np.array(r["rows_y"], np.int32), xc=np.array(r["xc"], np.int32), rule_width_px=r["rule_width_px"],
                  ys=np.array(r["ys"], np.int32), xs=np.array(r["xs"], np.int32)) for r in meta["rules"]]
    st = PS.StructureLayer(bits, rules, int(((bits & PS.STAFF_LINE_BIT) > 0).sum()), int(((bits & PS.BARLINE_BIT) > 0).sum()))
    pm = types.SimpleNamespace(assembly=types.SimpleNamespace(canvas=canvas), structure=st, masks=masks, scale=meta["scale"], sp=meta["sp"], strokes=[None] * len(masks))
    return pm, meta


BOX = (4429.2, 5464.9, 4437.8, 5504.8)


def _barline_row(rect):
    return types.SimpleNamespace(id="obs:1", value=list(rect), reader="cv_barline", detail=dict(owner="barline", unit="area", standing="READ"))


class TestTheLedger:
    def test_a_barlines_rectangle_holds_the_rule_that_has_carved_ink_inside_it(self):
        pm, _ = _page_map()
        L = PL.GatherLedger(pm)
        rect = (BOX[0] - 10, BOX[1] - 5, BOX[2] + 10, BOX[3] + 5)
        got = L.strokes_of_row(_barline_row(rect), "barline")
        assert got and all(i >= L.n_strokes for i in got) and set(got.values()) == {"rule inside the rectangle"}
        paper = L.strokes_of_row(_barline_row((BOX[0] - 200, BOX[1], BOX[2] - 190, BOX[3])), "barline")
        assert paper == {}                                                         # the control fails on paper: the rectangle 190 px to the left holds no rule

    def test_the_ledger_is_append_only_the_first_holder_stays_the_first(self):
        pm, _ = _page_map()
        L = PL.GatherLedger(pm)
        L.hold(0, "barline", how="rule inside the rectangle", row="obs:1")
        L.hold(0, "clef", how="ink share in the rectangle", row="obs:9")
        assert L.held_by(0) == "barline" and L.holders(0) == ["barline", "clef"]
        assert [h.claimant for h in L.holds[0]] == ["barline", "clef"]
        assert L.held_by(1) is None

    def test_left_leaves_out_what_an_earlier_claimant_holds_and_keeps_what_a_sharing_claimant_holds(self):
        pm, _ = _page_map()
        rect = (BOX[0] - 30, BOX[1] - 30, BOX[2] + 30, BOX[3] + 30)
        free = PL.GatherLedger(pm).left(rect)["pieces"]
        assert free, "the window holds no piece: the fixture changed"
        L = PL.GatherLedger(pm)
        L.hold(free[0], "word")
        got = L.left(rect)
        assert free[0] not in got["pieces"] and got["held"][free[0]] == ["word"]
        assert free[0] in L.left(rect, share_with=("word",))["pieces"]             # a crossing Sean said is both marks': shared
        assert free[0] not in L.left(rect, share_with=("clef",))["pieces"]

    def test_a_label_is_seen_never_held(self):
        pm, _ = _page_map()
        L = PL.GatherLedger(pm)
        rect = (BOX[0] - 30, BOX[1] - 30, BOX[2] + 30, BOX[3] + 30)
        seen = L.left(rect)
        assert seen["labels"]["barline"] > 0 and L.holds == {}                    # the rule's ink is counted, and nothing in the ledger is the rule's until a CLAIM files it
        assert seen["held_rules"] == {}
        L.hold(L.rule_ordinal(0), "barline")
        assert L.left(rect)["held_rules"] == {L.rule_ordinal(0): ["barline"]}
        with pytest.raises(ValueError):
            L.left(rect, see_through=("clef",))
        assert L.left(rect, see_through=())["labels"] is None

    def test_the_two_seams_for_lane_2_373_are_there_and_unset(self):
        assert PL.GatherLedger.box_family_hook is None
        pm, _ = _page_map()
        L = PL.GatherLedger(pm)
        row = types.SimpleNamespace(id="obs:2", value="x", reader="r", detail=dict(owner="dynamic", unit="box"))
        assert L.strokes_of_row(row, "dynamic_text_box") == {}
        L.box_family_hook = lambda ledger, claimant, r: {3: "box ink"}
        assert L.strokes_of_row(row, "dynamic_text_box") == {3: "box ink"}


# ───────────── REAL, slow: Brahms tile 17 ─────────────

@pytest.mark.slow
def test_brahms_tile_17_page_stroke_4151_is_held_by_the_barline_and_the_control_fails_without_its_rows():
    """Page stroke 4151 on Brahms p8 (Sean's tile 17; `claim_order_settle_2378_inputs.json.gz`) is a carved barline rule: the ledger built from the page map and the saved
    claim rows holds it for the barline. FAILS when the barline's rows are left out (the planted fault)."""
    from tools.omr.staged import cell_map as CM
    from tools.omr.staged import claim_order_bench as B
    from tools.omr.staged import claim_order_replay as RP
    from tools.omr.staged import gather as G
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import page_strokes as PS
    from tools.omr.staged.review import rerun as RR
    plate, page, stroke = "brahms", 8, 4151
    rec = LR.load_slices(B.SLICES / plate / ("p%d" % page))
    [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
    local = G._system_local(pws.staves)
    pm = PS.map_page(pws, cells, local, RP.detections_from_rows(rec, cells, local), None)
    assert stroke >= len(pm.strokes) and stroke - len(pm.strokes) < len(pm.barlines)           # a carved rule, filed after the strokes
    log, _ = RR.rebuild_gather(rec)
    L = PL.GatherLedger(pm, page)
    assert L.absorb(log, "saved rows") > 0
    assert L.held_by(stroke) == "barline", L.holders(stroke)
    assert L.summary()["first_holder"].get("barline", 0) >= 1
    rec2 = {k: [r for r in rec[k] if (r.get("detail") or {}).get("owner") != "barline"] for k in ("observations", "abstentions")}
    rec2["verdicts"] = []
    log2, _ = RR.rebuild_gather(rec2)
    L2 = PL.GatherLedger(pm, page)
    L2.absorb(log2, "saved rows without the barline")
    assert L2.held_by(stroke) is None                                                           # the planted fault: nothing holds it
