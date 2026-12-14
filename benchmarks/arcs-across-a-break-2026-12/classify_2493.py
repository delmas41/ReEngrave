"""2.493 step 0 table: each tie that Sean's bar truth says leaves the last bar of a line (last token of a voice with '~'), followed through the 12-13 night's
exported file and the replayed arc binding (2.484's saved OFF arm on the same slices: l2484/jl/<plate>.off.extra.json). One row per tied NOTE.
usage: classify_2493.py   -> prints the table, writes classify_2493.json (ours; the truth ties are Sean's, the rest is the record's)."""
import json, re, collections
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
T = S + "truth2493/"
SYM = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261213-night/compare/rank/%s.tag-all.symbols.json"
PAGES = [("litolff", "imslp984073_2", 2), ("litolff", "imslp984073_3", 3), ("brahms", "imslp317803_1", 1)]
def norm(p): return re.sub(r"^([A-G])n(\d)", r"\1\2", p)
syms, ext = {}, {}
for plate in ("litolff", "brahms"):
    syms[plate] = json.load(open(SYM % plate))["hosts"]
    ext[plate] = json.load(open(S + "l2484/jl/%s.off.extra.json" % plate))
def edge_runs(plate):
    out = []
    seen = set()
    for v in ext[plate]:
        for x in v["detail"]["runs"]:
            L, R = x.get("left") or {}, x.get("right") or {}
            if (L.get("edge") or R.get("edge")) and (v["subject"], x["row"]) not in seen:
                seen.add((v["subject"], x["row"]))
                out.append((v["subject"], x))
    return out
E_RUNS = {p: edge_runs(p) for p in ext}
rows = []
for plate, f, page in PAGES:
    d = json.load(open(T + f + ".json"))
    last = {}
    for x in d["bars"]:
        p = x["place"]; k = (p["system"], p["staff"]); last[k] = max(last.get(k, -1), p["cell"])
    hosts = syms[plate]
    nsys_page = max(int(h["rg"].split("/")[2]) for h in hosts if h["rg"].startswith("glyph/%d/" % page)) + 1
    for x in d["bars"]:
        p = x["place"]; ev = x.get("events") or ""
        if p["cell"] != last[(p["system"], p["staff"])]:
            continue
        for voice in ev.split("||"):
            toks = voice.split()
            if not toks or "~" not in toks[-1] or toks[-1].startswith("r/"):
                continue
            for pitch in [norm(q) for q in toks[-1].split("/")[0].split("+")]:
                npage, nsys = (page, p["system"] + 1) if p["system"] + 1 < nsys_page else (page + 1, 0)
                rows.append(dict(plate=plate, page=page, system=p["system"], staff=p["staff"], name=p["staff_name"], bar=p["bar"], pitch=pitch, cell=p["cell"], npage=npage, nsys=nsys))
for r in rows:
    hosts = syms[r["plate"]]
    pre = "glyph/%d/%d/%d/%d/" % (r["page"], r["system"], r["staff"], r["cell"])
    lastc = [h for h in hosts if h["rg"].startswith(pre) and h["kind"] == "note"]
    cand = [h for h in lastc if norm(h["pitch"] or "") == r["pitch"]]
    npre = "glyph/%d/%d/%d/0/" % (r["npage"], r["nsys"], r["staff"])
    firstc = [h for h in hosts if h["rg"].startswith(npre) and h["kind"] == "note"]
    ncand = [h for h in firstc if norm(h["pitch"] or "") == r["pitch"]]
    r["leave_hosts"] = [h["rg"] for h in cand]; r["arrive_hosts"] = [h["rg"] for h in ncand]
    r["tie_start"] = any("start" in (h["sub"].get("tie") or []) for h in cand)
    r["tie_stop"] = any("stop" in (h["sub"].get("tie") or []) for h in ncand)
    # leaving piece bound to one of the last bar's notes: an edge run on the right with a head in the last cell of this staff (any pitch: counted by cell)
    pg = "page/%d" % r["page"]
    lv = [(s, x) for s, x in E_RUNS[r["plate"]] if s == pg and (x.get("right") or {}).get("edge") and str((x.get("left") or {}).get("head", "")).startswith(pre)]
    r["leave_runs_in_cell"] = len(lv)
    npg = "page/%d" % r["npage"]
    ar = [(s, x) for s, x in E_RUNS[r["plate"]] if s == npg and (x.get("left") or {}).get("edge") and (str((x.get("right") or {}).get("head", "")).startswith(npre) or "nearer_note" in str(x.get("right")))]
    r["arrive_runs_in_cell"] = len(ar)
# one row per (plate,page,system,staff): counts of truth ties vs the record's states
by = collections.OrderedDict()
for r in rows:
    by.setdefault((r["plate"], r["page"], r["system"], r["staff"], r["name"], r["bar"]), []).append(r)
print("plate  page sys staff name           bar | truth ties | leaving note at its pitch | tie-start written | leaving edge runs bound in that bar | arriving note at its pitch | arriving edge runs gathered | tie-stop written")
tot = collections.Counter()
for k, rs in by.items():
    n = len(rs)
    ln = sum(1 for r in rs if r["leave_hosts"]); ts = sum(1 for r in rs if r["tie_start"])
    an = sum(1 for r in rs if r["arrive_hosts"]); te = sum(1 for r in rs if r["tie_stop"])
    lr = rs[0]["leave_runs_in_cell"]; ar = rs[0]["arrive_runs_in_cell"]
    print("%-7s p%d s%d t%-2d %-14s %-3s | %d | %d | %d | %d | %d | %d | %d" % (k[0], k[1], k[2], k[3], k[4][:14], k[5], n, ln, ts, lr, an, ar, te))
    tot["truth"] += n; tot["leave_note"] += ln; tot["start"] += ts; tot["leave_runs"] += min(lr, n); tot["arrive_note"] += an; tot["arrive_runs"] += min(ar, n); tot["stop"] += te
print(dict(tot))
json.dump(rows, open("classify_2493.json", "w"), indent=0)
