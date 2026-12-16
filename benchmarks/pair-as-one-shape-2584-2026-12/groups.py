"""2.584: the failures grouped by what the ink shows (measured features; the slur/tie group was confirmed on crops)."""
import json, sys, collections

TR = json.load(open("/private/tmp/claude-501/s/939606582134/scratchpad/l2578/trace.json"))["truth"]
def crowded(r):
    return any(n["plate"] == PLATE and n["page"] == r["page"] and n["key"] == r["key"] and n["t"] != r["t"] and abs(n["x"] - r["x"]) < 2.0 * r["u"] for n in TR)
def group(r):
    m = r["m"]
    if not m["ok"]: return "no head ink at the middle (heads apart, middle white or line only)"
    if r["kind"] != "lone" and m["n_heads"] == 1: return "two heads not one shape (white or a bare line between them)"
    if crowded(r): return "a neighbouring chord inside the head's columns (notes under 2 spaces apart)"
    if r["far"]: return "on ledger lines (a short ledger taken as head edge, or a line through a hollow head)"
    return "other in-staff (slur/tie or stem ink at an end; checked on crops)"
PLATE = sys.argv[2] if __name__ == "__main__" else "litolff"
if __name__ == "__main__":
  res = json.load(open(sys.argv[1]))["items"]
  fails = collections.defaultdict(list)
  for r in res:
      if r["kind"] == "lone":
          if r["m"]["ok"] and not r.get("shape_pos_right"): fails["lone heads broken"].append(r)
      elif not r.get("shape_both_right"): fails["pairs not both right (file %s)" % ("right" if r["written"] == "right" else "wrong")].append(r)
  for k, rs in fails.items():
      print(k, len(rs))
      for g, n in collections.Counter(group(r) for r in rs).most_common(): print("   %3d  %s" % (n, g))
