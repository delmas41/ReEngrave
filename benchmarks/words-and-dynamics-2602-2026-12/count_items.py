"""2.602 r1 study (read-only): every word and dynamic of Sean's nine truth pages, scored by bar_truth on the saved reading d1f8983df.
Writes items.json (one row per item) to the scratch dir given as argv[1]."""
import json, sys, collections
from tools.omr.staged import bar_truth as BT
B = "library/_shared-records/sample-baselines/d1f8983df4747699c96fe071a9145d10796fa6ec"
ARMS = [("litolff", f"{B}/litolff/litolff.off.musicxml", [2, 4, 6, 8, 9, 10]),
        ("litolff", f"{B}/litolff/companion/litolff.off.musicxml", [3]),
        ("brahms", f"{B}/brahms/brahms.off.musicxml", [4]),
        ("brahms", f"{B}/brahms/companion/brahms.off.musicxml", [1])]
out = []
for plate, xml, pages in ARMS:
    r = BT.score_file(open(xml).read(), plate, pages)
    for it in r["items"]:
        if it["kind"] in ("mark:word", "mark:dynamic"):
            it = dict(it); it["plate"] = plate; out.append(it)
json.dump(out, open(sys.argv[1] + "/items.json", "w"), indent=0, default=str)
c = collections.Counter((i["plate"], i["kind"], i["verdict"], "extra" if i["sub"].startswith("extra") else "his", i.get("seen")) for i in out)
for k, v in sorted(c.items()):
    print(k, v)
