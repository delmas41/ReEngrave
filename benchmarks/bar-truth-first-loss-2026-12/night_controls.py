"""ROADMAP 2.507 -- the five overnight hand counts, reproduced by `bar_truth` on the 12-13 night export, and the ranking by first loss.

    python3 benchmarks/bar-truth-first-loss-2026-12/night_controls.py [RANK_DIR]
"""
import collections
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import bar_truth as BT   # noqa: E402

RANK = ROOT / "library/_shared-records/overnight-20261213-night/compare/rank"
if not RANK.exists():
    RANK = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261213-night/compare/rank")
RANK = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RANK
res = {p: BT.score_file((RANK / ("%s.tag-all.musicxml" % p)).read_text(), p) for p in ("litolff", "brahms")}
L, B = res["litolff"]["items"], res["brahms"]["items"]
key = BT._ikey
hang = lambda i: tuple(i["root"]) != key(i)
hid = lambda i: i["seen"] == "hidden"

ties = [i for i in L if i["kind"] == "tie" and i["verdict"] != "right" and hid(i)]
print("1 ties hidden on Litolff p2+p3 that hang on a note: %d of %d   (hand count 32 of 40)" % (sum(map(hang, ties)), len(ties)))
sl = [i for i in L if i["kind"] == "slash" and i["verdict"] != "right"]
print("2 slashes on Litolff p2+p3 that hang on a missing or wrong note: %d of %d   (hand count 9 of 15)" % (sum(map(hang, sl)), len(sl)))
un = [i for i in B if i["kind"] == "pitch" and i["verdict"] == "unread"]
print("3 Brahms p1 unwritten pitches written right at a shifted time: %d of %d   (hand count 18 of 26)" % (sum(i.get("via") == "shifted" for i in un), len(un)))
print("   per bar:", dict(sorted(collections.Counter(i["where"] for i in un if i.get("via") == "shifted").items())))
print("   per bar, all unwritten:", dict(sorted(collections.Counter(i["where"] for i in un).items())))
print("4 chord mispairing: see score_bar (pairing by pitch first); old-vs-new table is in FINDINGS (7 of the 42 hidden wrong pitches become unwritten)")
for p in ("litolff", "brahms"):
    items = res[p]["items"]
    print()
    print("== %s, pages %s" % (p, res[p]["covered"]))
    for x in BT.ranking_lines(items, p):
        print(x)
