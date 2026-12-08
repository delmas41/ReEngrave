"""ROADMAP 2.378 stage 6c: Brahms p22 cut from the 20261202-night record (one streamed pass per array, `lane_report.ensure_slices`: never loads the record whole; no gather).
usage: cut_p22.py   -> prints the slice directory; writes rows only."""
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR

d = LR.ensure_slices("brahms", [22], "20261202-night")
print(d)
