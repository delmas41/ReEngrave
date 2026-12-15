"""2.546 step 2: the FILE level. For each truth item BASE leaves unwritten (and each extra), is it written / right in +1 (and the other arms)?
Reuses 2.535's own scorer (`bar_truth.score_file`) on the saved MusicXML. Writes files.json."""
import json, sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tools.omr.staged import bar_truth as BT
TRUTH_PAGES = {"litolff": [2, 3], "brahms": [1]}
WORK = pathlib.Path(sys.argv[1])
def items_of(plate, arm):
    xml = (WORK / ("%s.%s.musicxml" % (plate, arm))).read_text()
    r = BT.score_file(xml, plate, TRUTH_PAGES[plate])
    return {BT._key(i): i for i in r["items"]}
def slim(i):
    return None if i is None else dict(verdict=i["verdict"], got=i.get("got"), flag=i.get("flag"), truth=i.get("truth"), where=i.get("where"), t=i.get("t"), seen=i.get("seen"))
out = {}
for plate in TRUTH_PAGES:
    arms = {a: items_of(plate, a) for a in ["base1", "xp1", "xm1", "xp2"]}
    keys = set()
    for a in arms.values():
        keys |= set(a)
    out[plate] = [dict(key=[str(x) for x in k], **{a: slim(arms[a].get(k)) for a in arms}) for k in sorted(keys, key=lambda k: tuple(str(x) for x in k))]
    print(plate, len(out[plate]), flush=True)
json.dump(out, open(sys.argv[2], "w"))
