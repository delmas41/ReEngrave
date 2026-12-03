"""2.384: the detector box of each of the sorted 40, in staff spaces (h x w), with OUR look at it (not judged). Look only."""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools.omr.staged import lane_report as LR  # noqa: E402

s = json.loads((HERE / "sample40.json").read_text())
A = {7: "real", 9: "oth", 11: "arc", 12: "oth", 13: "oth", 14: "acc", 15: "acc", 18: "oth", 19: "arc", 20: "oth"}
B = {2: "rest", 7: "acc", 8: "rest", 13: "rest", 14: "rest", 15: "rest", 16: "rest"}
rows = []
for i, r in enumerate(s, 1):
    k = A.get(i, "real") if i <= 20 else B.get(i - 20, "real")
    u = LR.PLATES[r["plate"]]["unit"]
    b = r["box"]
    rows.append((round((b[3] - b[1]) / u, 2), round((b[2] - b[0]) / u, 2), k, r["plate"][0], i))
for x in sorted(rows):
    print(x)
