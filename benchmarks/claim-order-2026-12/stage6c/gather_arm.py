"""ROADMAP 2.378 stage 6c: read ONE arm (OMR_BRACKET_OWN_INK off or on) of one plate's short-check pages with the same call `lane_report` makes (`gather_one`: master cell map,
shared detector cache, OCR server off). usage: gather_arm.py PLATE off|on   (run from the worktree root, under the machine lock, one at a time)"""
import json
import os
import pathlib
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR

LR.CELL_MAP = LR.CELL_MAP_ROOT
D = "out/lane-report/s6c"
sample = json.load(open(D + "/short-sample.json"))
plate, arm = sys.argv[1], sys.argv[2]
fe = {"OMR_BRACKET_OWN_INK": "1" if arm == "on" else "0"}
work = pathlib.Path(D + "/work")
work.mkdir(parents=True, exist_ok=True)
print(plate, arm, LR.gather_one(plate, arm, fe, LR.loaded_pages(sample, plate), work, dict(os.environ)), flush=True)
