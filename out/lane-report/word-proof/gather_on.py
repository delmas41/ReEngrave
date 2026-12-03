"""Read the word-ON arm (HEADER 1, LEDGER 1, WORD 1) of one plate's short-check pages, same pages as the saved two-on arm."""
import json, os, pathlib, sys
sys.path.insert(0, '.')
from tools.omr.staged import lane_report as LR
LR.CELL_MAP = LR.CELL_MAP_ROOT
D = 'out/lane-report/word-proof'
sample = json.load(open(D + '/short-sample.json'))
plate = sys.argv[1]
fe = {'OMR_HEADER_OWN_INK': '1', 'OMR_GATHER_LEDGER': '1', 'OMR_WORD_OWN_INK': '1'}
print(plate, LR.gather_one(plate, 'on', fe, LR.loaded_pages(sample, plate), pathlib.Path(D + '/work'), dict(os.environ)), flush=True)
