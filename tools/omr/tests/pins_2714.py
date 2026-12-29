"""ROADMAP 2.714: the tests that assert how a flag was read BEFORE the flags were counted from their own ink are held to the switch OFF.

`OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK` ON (Sean 2026-12-28: *"Don't let the box and the ink interfere, and make sure you're just counting the ink."*) takes
no count from a flag box, and `flag_strokes` replaces the older stem-tip readers. Each pin below names which of the two the test asserts."""

import os
from unittest import mock

_OFF = {"OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK": "0"}

#: the test gives a flag BOX and expects the box to give the count, the level or the presence of a flag
BOX_GIVES_THE_COUNT = mock.patch.dict(os.environ, _OFF)
#: the test is of the older tip readers in GATHER: their box blockers, box head edges, window witnesses, reason words and row details
OLD_TIP_READERS = mock.patch.dict(os.environ, _OFF)
#: the test hands ADJUDICATE a tip row only the older readers file (witness shape / window, a dispute, `runs_on`) and asserts their rules on it
OLD_TIP_ROWS = mock.patch.dict(os.environ, _OFF)
