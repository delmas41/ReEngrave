import sys, json, collections
sys.path.insert(0, "benchmarks/neighbour-fragments-2026-12/scripts")
from classify import load, classify
def tier(d):
    """T1 decided owner is another staff; T2 undecided, ink stands on another staff's lines (not this one's), no rung toward this staff;
    T3 undecided, in the gap, nearer another staff; U this staff's or undecided-near-own."""
    if d["kind"] != "ok": return "U"
    own = d["owner"]
    if own and own[0] != d["own_key"]: return "T1"
    if own and own[0] == d["own_key"]: return "U"      # decided THIS staff's
    if d["gown"] == 0.0: return "U"
    if d["on_other"] and not d["rung_own"]: return "T2"
    if d["near"] and abs(d["near"][1]) < abs(d["gown"]) and not d["rung_own"]: return "T3"
    return "U"
def red_cells(S):
    r = json.load(open(S + "/report.json")); out = {}
    for b in (r.get("bars_written_red") or {}).get("bars_list", []):
        out["staff/%d/%d/%d|%d" % (b["page"], b["system"], b["staff"], b["cell"])] = "red"
    for b in (r.get("partial_bars") or {}).get("bars", []):
        k = "staff/%d/%d/%d|%d" % (b["page"], b["system"], b["staff"], b["cell"])
        out.setdefault(k, "partial:" + str(b.get("status")))
    return out
def summarize(S, tag):
    c, R = load(S)
    rows = collections.Counter(); per = {}
    for ck, cell in c["cells"].items():
        blocked = any(set(u["sub"] for u in cell["unplaced"]) & set(x["subs"]) for x in c["calls"])
        ts = [tier(classify(u["sub"], R)) for u in cell["unplaced"]]
        nb = [t for t in ts if t != "U"]
        kind = "neighbour_only" if nb and len(nb) == len(ts) else ("own_only" if not nb else "both")
        kind_strict = "T1only" if ts and all(t == "T1" for t in ts) else ("T1T2only" if all(t in ("T1","T2") for t in ts) else ("own_only" if not nb else "both"))
        per[ck] = (blocked, ts, kind, kind_strict)
    per["_red"] = red_cells(S)
    return per
if __name__ == "__main__":
    for S in sys.argv[1:]:
        per = summarize(S, S)
        print("==", S)
        for scope in ("blocked", "all"):
            cnt = collections.Counter(); cnt2 = collections.Counter()
            for ck, v in per.items():
                if ck == "_red": continue
                b, ts, k, ks = v
                if scope == "blocked" and not b: continue
                cnt[k] += 1; cnt2[ks] += 1
            print(scope, dict(cnt), dict(cnt2))
        red = per["_red"]; cr = collections.Counter(); cr2 = collections.Counter()
        for ck, st in red.items():
            if ck in per:
                cr[per[ck][2]] += 1; cr2[(per[ck][3])] += 1
            else: cr["no_unplaced"] += 1
        print("RED/partial bars", len(red), "by unplaced class", dict(cr), dict(cr2))
