"""ROADMAP 2.477: the meter at a line's start on a third publisher, and a movement cut on margin text that names nothing.

Controls are built from the held-out records' own rows (Dvorak 9 / Simrock 1894, imslp405834; Dvorak 8 / Novello 1892,
imslp405841; saved by 2.471) and, in the slow tier, from the real page rasters. Each must fail OFF and pass ON; the
never-cases (a real movement start with names; Litolff headers that print no meter) must not move.
"""
from __future__ import annotations

import os
import unittest
from pathlib import Path

import pytest

from tools.omr import time_signature_locator as T
from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401 -- registers ADJUDICATE
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import movement as MOV
from tools.omr.staged.record import Kind, Log, Outcome, Q, READERS

DOC = R.DOCUMENT
SPEC = adjudicate.REGISTRY[Q.MOVEMENT_SPANS]

#: Simrock p4 system 0's labels as the record files them (reader_alias = the lexicon hit).
SIMROCK_P4_NAMES = [("Flauti.", "flauti"), ("Oboi.", "oboi"), ("Clarinetti in A.", "clarinetti"), ("Fagotti.", "fagotti"),
                    ("Corni I. II. in E.", "corni"), ("Corni III. IV. in C.", "corni"), ("Trombe in E.", "trombe"),
                    ("Tromboni I. II.", "tromboni"), ("Trombone basso.", "trombone"), ("Tympani A. E. H.", "tympani"),
                    ("Violino I.", "violino"), ("Violino II.", "violino"), ("Viola.", "viola"),
                    ("Violoncello.", "violoncello"), ("Contrabasso.", "contrabasso")]
#: Simrock p7 system 0's "labels": OCR of the music left of a staff extent that starts ~1250 px late (no alias on any).
SIMROCK_P7_NOISE = ["a: |” iw. eas eS ee SSS 0 Fey", "a | SSS am’ than", "¢ 4 A) a Ses 6 ee Vee l/ VG, uo ee",
                    "mes 7 ad CF’ eee", "Dp |i QAIP", "} 4 wy. er | PAS", "4 Blan BAYS.", "Bila ee TY)", "he | LY: Rad |",
                    "raw | a.", "| 4 — s SES wo... ~~ SE ma’ ase w. ave", "ag. a’ za: — ——$ /.. VT = 4A",
                    "Gee hs \\' — Ses 2 7 ia Ae Ri) 7.", "he . Rud |", "he | wm nad (7: Ai"]
#: (page, system) -> top staff's left edge (page px), as the record files `staff_extent`.
EXTENT = {(4, 0): 899.0, (9, 0): 899.0, (6, 1): 394.0, (7, 0): 1523.0, (7, 1): 297.0, (8, 0): 377.0}


def _system(log, page, sysnum, labels, n=15):
    for st in range(n):
        log.observe(R.staff(page, sysnum, st), Q.STAFF_LINES, [10, 20, 30, 40, 50], reader=READERS.GEOMETRY, frame="page")
        log.observe(R.staff(page, sysnum, st), Q.STAFF_EXTENT, [EXTENT[(page, sysnum)], 5000.0],
                    reader=READERS.GEOMETRY, frame="page")
    for st, lab in enumerate(labels):
        text, alias = lab if isinstance(lab, tuple) else (lab, "")
        log.observe(R.staff(page, sysnum, st), Q.MARGIN_LABEL, text, reader=READERS.TEXT_LAYER, frame="system_margin",
                    reader_confidence="high" if alias else "none", reader_alias=alias)


def _decide(build):
    log = Log()
    build(log)
    log.freeze()
    return adjudicate.adjudicate_one(log, SPEC, DOC)


class _Env(unittest.TestCase):
    def _arm(self, name, value):
        old = os.environ.get(name)
        os.environ[name] = value
        self.addCleanup(lambda: os.environ.pop(name, None) if old is None else os.environ.__setitem__(name, old))


class TestMovementNeedsNames(_Env):
    def simrock(self, log):
        _system(log, 4, 0, SIMROCK_P4_NAMES)
        _system(log, 6, 1, [])
        _system(log, 7, 0, SIMROCK_P7_NOISE)
        _system(log, 7, 1, [])
        _system(log, 8, 0, [])

    def test_off_by_default(self):
        os.environ.pop(MOV.MOVEMENT_NEEDS_NAMES_ENV, None)
        self.assertFalse(MOV.movement_needs_names_enabled())

    def test_simrock_p7_false_cut_off_then_gone_on(self):
        self._arm(MOV.MOVEMENT_NEEDS_NAMES_ENV, "0")
        off = _decide(self.simrock)
        self.assertIs(off.outcome, Outcome.DECIDED)
        self.assertEqual([b["system"] for b in off.detail["boundaries"]], ["system/7/0"])
        self._arm(MOV.MOVEMENT_NEEDS_NAMES_ENV, "1")
        on = _decide(self.simrock)
        self.assertIs(on.outcome, Outcome.ABSTAINED)
        self.assertEqual(on.reason, "no_boundary_detected")

    def test_never_side_a_real_reset_of_names_still_cuts(self):
        """Names that resolve to instruments after a system that printed none, with a wider indent: still a boundary ON."""
        def build_later(log):
            _system(log, 7, 1, [])
            _system(log, 8, 0, [])
            _system(log, 9, 0, SIMROCK_P4_NAMES)
        self._arm(MOV.MOVEMENT_NEEDS_NAMES_ENV, "1")
        on = _decide(build_later)
        self.assertIs(on.outcome, Outcome.DECIDED)
        self.assertEqual([b["system"] for b in on.detail["boundaries"]], ["system/9/0"])


class TestLineStartVocabulary(_Env):
    def test_off_by_default_and_scoped(self):
        os.environ.pop(T.ENV_METER_LINE_START, None)
        self.assertFalse(T.meter_line_start_enabled())
        self.assertNotIn((4, 8, "4/8"), T.DEFAULT_METERS)          # every plausibility list built from it is unchanged
        self.assertIn((4, 8, "4/8"), T.LINE_START_METERS)
        self.assertEqual(T.LINE_START_METERS[:len(T.DEFAULT_METERS)], T.DEFAULT_METERS)
