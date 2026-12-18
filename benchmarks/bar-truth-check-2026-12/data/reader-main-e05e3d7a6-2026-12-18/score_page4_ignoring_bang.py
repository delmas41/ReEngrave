# scratch only: score a page whose truth uses "!" (accidental printed though the key gives it) by ignoring the "!"
import sys
from tools.omr.staged import bar_truth as BT
_orig = BT._pitch
BT._pitch = lambda tok: _orig(tok.replace("!", ""))
sys.argv = ["bar_truth"] + sys.argv[1:]
BT.main() if hasattr(BT, "main") else None
