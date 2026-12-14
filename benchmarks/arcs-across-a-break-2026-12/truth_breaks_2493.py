"""2.493: the printed ties that leave the last bar of a line on Sean's truth pages (his bar truth: a '~' on a note in the LAST bar of a line), against the
exported file of the 12-13 night (tag-all symbols): is the tie written on the leaving note, on the arriving note, on both?
usage: truth_breaks_2493.py   (reads scratchpad/truth2493/*.json and the night symbols)"""
import json, re, collections
T = "/private/tmp/claude-501/s/939606582134/scratchpad/truth2493/"
SYM = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261213-night/compare/rank/%s.tag-all.symbols.json"
PAGES = [("litolff", "imslp984073_2", 2), ("litolff", "imslp984073_3", 3), ("brahms", "imslp317803_1", 1)]
def norm(p):
    p = p.replace("Bn", "B").replace("n", "") if re.match(r"^[A-G]n\d", p) else p
    return re.sub(r"^([A-G])n(\d)", r"\1\2", p)
def truth_notes(ev):
    """notes of the LAST bar's events with a tie mark: list of pitch names"""
    out = []
    for tok in ev.split():
        if tok in ("||",) or tok.startswith("r/") or tok == "R":
            continue
        body = tok.split("/")[0]
        if "~" in tok:
            for p in body.split("+"):
                out.append(norm(p))
    # chord with tie on the chord token: '/2~' applies to every pitch
    return out
res = []
syms = {}
for plate, f, page in PAGES:
    d = json.load(open(T + f + ".json"))
    if plate not in syms:
        syms[plate] = json.load(open(SYM % plate))["hosts"]
    hosts = syms[plate]
    last = {}
    for x in d["bars"]:
        p = x["place"]; k = (p["system"], p["staff"]); last[k] = max(last.get(k, -1), p["cell"])
    nsys = max(p["system"] for p in (x["place"] for x in d["bars"])) + 1
    for x in d["bars"]:
        p = x["place"]; ev = x.get("events") or ""
        if p["cell"] != last[(p["system"], p["staff"])] or "~" not in ev:
            continue
        # which tokens carry a tie: tokens ending with ~ (a '~' on a chord token ties all its notes; a 'Bb5/4~ Bb5/8' = the first)
        for tok in ev.split():
            if "~" not in tok or tok.startswith("r/"):
                continue
            for pitch in [norm(q) for q in tok.split("/")[0].split("+")]:
                res.append(dict(plate=plate, page=page, system=p["system"], staff=p["staff"], name=p["staff_name"], bar=p["bar"], pitch=pitch, tok=tok, cell=p["cell"]))
rows = []
for r in res:
    hosts = syms[r["plate"]]
    pre = "glyph/%d/%d/%d/%d/" % (r["page"], r["system"], r["staff"], r["cell"])
    cand = [h for h in hosts if str(h["rg"]).startswith(pre) and h["kind"] == "note" and norm(h["pitch"] or "") == r["pitch"]]
    # next line: same staff index, first cell
    nsys_in_page = max(int(h["rg"].split("/")[2]) for h in hosts if h["rg"].startswith("glyph/%d/" % r["page"])) + 1
    if r["system"] + 1 < nsys_in_page:
        nxt_page, nxt_sys = r["page"], r["system"] + 1
    else:
        nxt_page, nxt_sys = r["page"] + 1, 0
    npre = "glyph/%d/%d/%d/0/" % (nxt_page, nxt_sys, r["staff"])
    ncand = [h for h in hosts if str(h["rg"]).startswith(npre) and h["kind"] == "note" and norm(h["pitch"] or "") == r["pitch"]]
    # the arriving note is the first in time: smallest onset in the first bar
    r["start_hosts"] = [(h["rg"], h["pitch"], h["sub"].get("tie")) for h in cand]
    r["stop_hosts"] = [(h["rg"], h["pitch"], h["sub"].get("tie")) for h in ncand]
    s_ok = any("start" in (h["sub"].get("tie") or []) for h in cand)
    e_ok = any("stop" in (h["sub"].get("tie") or []) for h in ncand)
    r["leave_written"] = bool(cand) and s_ok; r["arrive_written"] = bool(ncand) and e_ok
    r["leave_note"] = bool(cand); r["arrive_note"] = bool(ncand)
    rows.append(r)
for r in rows:
    print("%-7s p%d s%d t%d %-14s bar %-3s %-5s | leave note %s tie-start %s | arrive note %s tie-stop %s" % (r["plate"], r["page"], r["system"], r["staff"], r["name"][:14], r["bar"], r["pitch"],
          "Y" if r["leave_note"] else "-", "Y" if r["leave_written"] else "-", "Y" if r["arrive_note"] else "-", "Y" if r["arrive_written"] else "-"))
c = collections.Counter((r["leave_note"], r["leave_written"], r["arrive_note"], r["arrive_written"]) for r in rows)
print(len(rows), c)
json.dump(rows, open("truth_breaks_2493.json", "w"), indent=0)

print("\n== per staff counts (printed tied notes at the line end by Sean's truth; tie starts written in the last bar; tie stops written in the next line's first bar; slur flags too)")
by = collections.OrderedDict()
for r in rows:
    by.setdefault((r["plate"], r["page"], r["system"], r["staff"], r["name"], r["bar"]), []).append(r)
tot = collections.Counter()
for (plate, page, sysi, staff, name, bar), rs in by.items():
    hosts = syms[plate]
    pre = "glyph/%d/%d/%d/%d/" % (page, sysi, staff, rs[0]["cell"])
    lastc = [h for h in hosts if str(h["rg"]).startswith(pre) and h["kind"] == "note"]
    nsys_in_page = max(int(h["rg"].split("/")[2]) for h in hosts if h["rg"].startswith("glyph/%d/" % page)) + 1
    npage, nsys = (page, sysi + 1) if sysi + 1 < nsys_in_page else (page + 1, 0)
    npre = "glyph/%d/%d/%d/0/" % (npage, nsys, staff)
    firstc = [h for h in hosts if str(h["rg"]).startswith(npre) and h["kind"] == "note"]
    n_t = len(rs)
    n_s = sum(1 for h in lastc if "start" in (h["sub"].get("tie") or []))
    n_ss = sum(1 for h in lastc if "start" in (h["sub"].get("slur") or []))
    n_e = sum(1 for h in firstc if "stop" in (h["sub"].get("tie") or []))
    n_es = sum(1 for h in firstc if "stop" in (h["sub"].get("slur") or []))
    print("%-7s p%d s%d t%d %-14s bar %-3s truth ties %d | last bar: notes %d tie-start %d slur-start %d | next line first bar: notes %d tie-stop %d slur-stop %d" % (plate, page, sysi, staff, name[:14], bar, n_t, len(lastc), n_s, n_ss, len(firstc), n_e, n_es))
    tot["truth"] += n_t; tot["tie_start"] += min(n_s, n_t); tot["tie_stop"] += min(n_e, n_t)
print(tot)
