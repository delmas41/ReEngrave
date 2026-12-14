"""OFF vs ON: which cells' unplaced shrank, which blocked bars now place, which red bars cleared / appeared; what the report filed."""
import sys, json
sys.path.insert(0, "benchmarks/neighbour-fragments-2026-12/scripts")
from tiers import red_cells
off, on = sys.argv[1], sys.argv[2]
co = json.load(open(off + "/cells.json")); cn = json.load(open(on + "/cells.json"))
ro, rn = red_cells(off), red_cells(on)
print("red/partial bars OFF %d ON %d" % (len(ro), len(rn)))
print(" cleared:", sorted(set(ro) - set(rn)))
print(" appeared:", sorted(set(rn) - set(ro)))
bo = {u for x in co["calls"] if not x["placed"] for u in x["subs"]}
bn = {u for x in cn["calls"] if not x["placed"] for u in x["subs"]}
po = {tuple(x["subs"]) for x in co["calls"]}; pn = {tuple(x["subs"]) for x in cn["calls"]}
print("blocked-voice bars OFF", len(co["calls"]), "ON", len(cn["calls"]))
rep = json.load(open(on + "/report.json")).get("neighbour_fragments", {})
print("filed as neighbour fragments:", rep.get("total"), rep.get("by_how"))
for c in co["calls"]:
    still = any(set(c["subs"]) & set(x["subs"]) for x in cn["calls"])
    cell = "/".join(c["subs"][0].split("/")[1:5])
    print("  blocked OFF", cell, "n=%d" % len(c["subs"]), "-> still blocked" if still else "-> now placed")
