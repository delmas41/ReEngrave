"""The step-0 table from an OFF dump and an ON dump: per plate and page set, bars whose unplaced list the rule empties (neighbours' fragments ALONE),
leaves whole (this staff's own / undecided glyphs only), or only thins (BOTH); for the bars whose voice placing was blocked, and for red bars."""
import sys, json, collections
sys.path.insert(0, "benchmarks/neighbour-fragments-2026-12/scripts")
from tiers import red_cells
def page_of_cell(ck): return int(ck.split("/")[1])
def table(off, on, pages):
    co = json.load(open(off + "/cells.json")); cn = json.load(open(on + "/cells.json"))
    ro, rn = red_cells(off), red_cells(on)
    blocked_off = [x for x in co["calls"] if not x["placed"]]
    bcells = {"staff/%s/%s/%s|%s" % tuple(x["subs"][0].split("/")[1:5]) for x in blocked_off}
    out = {}
    for scope, keyset in (("blocked_voice_bars", bcells), ("red_or_partial_bars_with_unplaced", {k for k in ro if k in co["cells"]}), ("all_cells_with_unplaced", set(co["cells"]))):
        cnt = collections.Counter()
        for ck in keyset:
            if ck not in co["cells"] or page_of_cell(ck) not in pages: continue
            before = len(co["cells"][ck]["unplaced"]); after = len(cn["cells"].get(ck, {}).get("unplaced", []))
            cnt["alone" if after == 0 else ("both" if after < before else "own_only")] += 1
        out[scope] = dict(cnt)
    red_gone = sorted(k for k in set(ro) - set(rn) if page_of_cell(k) in pages)
    red_new = sorted(k for k in set(rn) - set(ro) if page_of_cell(k) in pages)
    placed_now = []
    for x in blocked_off:
        k = "staff/%s/%s/%s|%s" % tuple(x["subs"][0].split("/")[1:5])
        if page_of_cell(k) in pages and not any(set(x["subs"]) & set(y["subs"]) for y in cn["calls"]):
            placed_now.append((k, ro.get(k), rn.get(k)))
    return out, red_gone, red_new, placed_now, sum(1 for k in ro if page_of_cell(k) in pages), sum(1 for k in rn if page_of_cell(k) in pages)
if __name__ == "__main__":
    off, on = sys.argv[1], sys.argv[2]; pages = {int(p) for p in sys.argv[3].split(",")}
    o, g, n, pn, ro, rn = table(off, on, pages)
    print(off.split("/")[-1], "pages", sorted(pages))
    for k, v in o.items(): print("  ", k, v)
    print("   red/partial bars OFF %d ON %d; cleared %d %s; appeared %d %s" % (ro, rn, len(g), g, len(n), n))
    print("   blocked bars now placed:", pn)
