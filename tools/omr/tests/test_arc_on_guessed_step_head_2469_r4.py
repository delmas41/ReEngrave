"""ROADMAP 2.469 round 4 -- never a plain slur or tie on a note we guessed (STAGED EXPORT, `OMR_CHORD_HEAD_AT_ITS_STEP`).

The case is the real one from Sean's bar truth, Litolff p2 Flutes bar 48 -> p3 bar 49 (Sean: D6+F6 half notes tied across the system):
the rule read the D6 head (`glyph/2/1/0/14/7`, blue) and the page arc bound to it was written as a PLAIN slur ending on p3's
`glyph/3/0/0/0/15`. The keys below are that record's own; the end-to-end proof is the p2 + p3 read (lane report, bar truth: the plain
slur gone, the bar marked `arc: tie or slur unread`).
"""
import collections

from tools.omr.staged import export as E
from tools.omr.staged import dyad_head_rescue as DHR
from tools.omr.staged.record import Q

HEAD_RULE = "glyph/2/1/0/14/7"       # the head this rule wrote (p2 Flutes bar 48, D6)
HEAD_READ = "glyph/2/1/0/14/5"       # the F6 already read
NEXT_BAR = "glyph/3/0/0/0/15"        # p3 Flutes bar 49 D6


class _Rec:
    def __init__(self, rows):
        self.rows = rows

    def obs_of(self, q):
        return self.rows if q == Q.GLYPH_BOX else []


def _rec():
    return _Rec([{"subject": HEAD_RULE, "detail": {"read_as": DHR.STEP_SOURCE_READ}},
                 {"subject": HEAD_READ, "detail": {}}])


def _spans():
    d = lambda g: {"glyph": g, "category": "notehead"}
    on_rule = ((0, 1.0), (1, 2.0), d(HEAD_RULE), d(NEXT_BAR))
    on_read = ((0, 1.0), (1, 2.0), d(HEAD_READ), d(NEXT_BAR))
    return on_rule, on_read


def test_flag_off_no_head_is_the_rules(monkeypatch):
    """The control that can fail: the same record with the flag OFF names no head as the rule's, so `_pair_arcs` (which holds arcs only
    `if step_heads`) writes the plain slur on the D6 as before; with the flag ON the next test holds it."""
    monkeypatch.delenv(DHR.STEP_ENV, raising=False)
    assert E._step_rule_heads(_rec()) == set()


def test_flag_on_arc_on_the_rules_head_is_held_and_marked(monkeypatch):
    monkeypatch.setenv(DHR.STEP_ENV, "1")
    heads = E._step_rule_heads(_rec())
    assert heads == {HEAD_RULE}
    on_rule, on_read = _spans()
    halves, held, counters = [], set(), collections.Counter()
    kept = E._hold_arcs_on_guessed_step_heads([on_rule, on_read], heads, "slur", halves, held, counters)
    assert kept == [on_read]                                  # the arc on a head already read stays
    assert len(halves) == 1 and halves[0]["det"] is on_rule[2] and halves[0]["which"] == "both" and halves[0]["kind"] == "arc"
    assert halves[0]["key"] in held
    assert counters["arc_held_on_a_guessed_step_head_slur"] == 1


def test_a_tie_stays_the_records_verdict(monkeypatch):
    """A tie joins two heads of one pitch (the record's pairing reads both): measured on Litolff p2 + p3, holding ties on the rule's heads
    turned two right ties of Sean's bars into marked-unread ones. Only slurs are held."""
    monkeypatch.setenv(DHR.STEP_ENV, "1")
    on_rule, _ = _spans()
    halves, held = [], set()
    assert E._hold_arcs_on_guessed_step_heads([on_rule], {HEAD_RULE}, "tie", halves, held, collections.Counter()) == [on_rule]
    assert not held
