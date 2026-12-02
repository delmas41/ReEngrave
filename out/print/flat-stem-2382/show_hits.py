import json
import pathlib
d = json.load(open(pathlib.Path(__file__).parent / "count.json"))
print({k: len(v) for k, v in d["pages"].items()}, d["n_acc"])
for h in d["hits"]:
    print(h["plate"], h["page"], h["glyph"], h["cls"], "flat" if h["flat"] else "other-class", h["released"], [round(x) for x in h["box"]])
