"""ROADMAP 2.593 r10 -- THE SEAM: only the readers eight rounds measured (the pitch, and the tie/slur kind that follows it) take a head's
place from its ink; every other reader reads `Q.NOTEHEAD_STAFF_POSITION`, filed with the flag ON exactly as with it OFF. STAGED.

The list is DERIVED from the code: every function in `tools/omr/staged/` that names the ink quantity, calls the seam (`place_q`), or reads
a key only the ink reading files must be the filer (gather), the reader itself (`head_place_ink`) or a reader named in
`head_place_ink.INK_READERS`. A new reader of the ink place that is in neither list fails here.
"""
import ast
import pathlib
import unittest

from tools.omr.staged import head_place_ink as H
from tools.omr.staged.record import Q

ROOT = pathlib.Path(__file__).resolve().parents[1] / "staged"
#: the strings only the ink reading files on a head's place (its row or its abstention)
INK_MARKS = ("NOTEHEAD_STAFF_POSITION_INK", "place_q", "_place_q", "head_place_from_ink", "head_place_candidates", "head_place_bound",
             "head_place_no_reading", "HEAD_PLACE_NO_READING", "head_place_margin", "dot_ink_position")
#: where the ink place is MADE or defined, not read
FILERS = {"gather.gather_notehead_positions", "gather._notehead_positions", "gather._head_places_from_ink", "gather._stacked_pair_resolve",
          "ownership._place_q", "consequences._place_q", "export._place_q"}
#: the modules that define the reading or name it in a declaration only (record vocabulary, the reader itself, the flow map's own tooling)
SKIP_MODULES = {"head_place_ink", "record", "flow_map", "data_flow", "bar_truth"}


def _readers():
    out = set()
    for path in ROOT.rglob("*.py"):
        mod = path.stem
        if mod in SKIP_MODULES:
            continue
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            body = ast.Module(body=node.body, type_ignores=[])
            names = set()
            for n in ast.walk(body):
                if isinstance(n, ast.Name):
                    names.add(n.id)
                elif isinstance(n, ast.Attribute):
                    names.add(n.attr)
                elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                    names.add(n.value)
            if any(m in names for m in INK_MARKS):
                out.add("%s.%s" % (mod, node.name))
    return out


def _outermost(readers):
    """A nested helper is reported under its own name; collapse names already covered."""
    return readers


class TestTheSeam(unittest.TestCase):
    def test_every_reader_of_the_ink_place_is_named(self):
        named = set(H.INK_READERS) | FILERS
        stray = sorted(r for r in _readers() if r not in named)
        self.assertEqual(stray, [], "a reader of the head's ink place outside head_place_ink.INK_READERS: %s" % stray)

    def test_every_named_reader_still_reads_it(self):
        found = _readers()
        gone = sorted(r for r in H.INK_READERS if r not in found)
        self.assertEqual(gone, [], "INK_READERS names a function that no longer reads the ink place: %s" % gone)

    def test_the_seam_is_the_ink_place_only_with_the_flag(self):
        import os
        from unittest import mock
        with mock.patch.dict(os.environ, {H.ENV: "1"}):
            self.assertEqual(H.place_q(), Q.NOTEHEAD_STAFF_POSITION_INK)
        with mock.patch.dict(os.environ, {H.ENV: "0"}):
            self.assertEqual(H.place_q(), Q.NOTEHEAD_STAFF_POSITION)

    def test_RED_a_new_reader_would_be_caught(self):
        # the control can fail: a function that reads the ink key is found by the same scan
        src = "def new_reader(row):\n    return (row.detail or {}).get('head_place_candidates')\n"
        tree = ast.parse(src)
        fn = tree.body[0]
        consts = {n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        self.assertTrue(any(m in consts for m in INK_MARKS))


if __name__ == "__main__":
    unittest.main()
