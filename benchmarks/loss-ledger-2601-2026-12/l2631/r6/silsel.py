import json, sys
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r5")
PL, fn, out = sys.argv[1], sys.argv[2], sys.argv[3]
import sc5
rows = sc5.load(fn)
sel = [r for r in rows if r["lab"] in ("one_off", "further") and not r["f"].get("ok")]
sel.sort(key=lambda r: (r["f"].get("why") or "", r["page"]))
json.dump(sel, open(out, "w"), default=float)
for i, r in enumerate(sel): print(i + 1, r["page"], r["where"], r["his"], r["f"].get("why"))
