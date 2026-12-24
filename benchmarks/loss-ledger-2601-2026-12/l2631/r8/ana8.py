"""ROADMAP 2.631 r8: the route every far head takes to its written place, from trace8.py's rows; lost against right by route.
usage: ana8.py TRACE.json [LIST]"""
import json, sys, re, collections
T = json.load(open(sys.argv[1]))
LIST = len(sys.argv) > 2


def last(d, q):
    x = d.get(q) or []
    return x[-1] if x else None


def route(r):
    o, a, v = r["obs"], r["abst"], r["ver"]
    geo = last(o, "notehead_staff_position")
    gpos = None if geo is None else int(round(float(geo["value"])))
    ink = last(o, "notehead_staff_position_ink")
    ipos = None if ink is None else int(round(float(ink["value"])))
    far = last(o, "far_head_ledger_position")
    fabs = last(a, "far_head_ledger_position")
    npv = last(v, "notehead_position")
    pv = last(v, "pitch")
    hn = last(v, "half_note_head_place")
    own = [x for x in (o.get("far_head_owner_ledger") or []) if (x["detail"] or {}).get("candidate") == "staff/%d/%d/%d" % (r["page"], r["sys"], r["staff"])]
    own = own[-1]["detail"] if own else {}
    x = dict(gpos=gpos, ipos=ipos, hpos=r["pos_his"])
    if npv is not None and npv["outcome"] in ("decided", "Outcome.DECIDED", "DECIDED") and npv["value"] is not None:
        lr = (npv["detail"] or {}).get("ledger_reason") or ""
        m = re.match(r"(on|in the space beyond) ledger (\d+) \(([^;]+);", lr)
        how = m.group(3) if m else lr[:40]
        kind = ("on" if m and m.group(1) == "on" else "space") if m else "?"
        x.update(stage="ADJUDICATE ledger count", rt="ledger:%s:%s" % (kind, how), lpos=int(npv["value"]), lk=(int(m.group(2)) if m else None),
                 chord=("chord_split" in lr or "third" in lr), box_source=(npv["detail"] or {}).get("box_source"),
                 line_y=own.get("line_y"), between=own.get("rungs_between"))
    elif npv is not None:
        why = (npv["detail"] or {}).get("ledger_reason") or npv.get("reason")
        x.update(stage="ADJUDICATE abstained -> box row", rt="abstain:%s" % (str(why).split(" (")[0][:50]), lpos=None)
    else:
        x.update(stage="not far by the box (no ledger read)", rt="geometry_only", lpos=None)
    x["pitch_reason"] = None if pv is None else pv["reason"]
    x["pitch"] = None if pv is None else pv["value"]
    x["hn"] = None if hn is None else (hn["outcome"], hn["value"], hn["reason"])
    w = r.get("written") or {}
    x["wpitch"], x["blue"] = w.get("pitch"), w.get("blue")
    return x


rows = []
for r in T:
    x = route(r)
    x.update({k: r[k] for k in ("pl", "page", "where", "lab", "kind", "side", "rg", "his", "got7", "nh", "fin", "fin_why", "q_his", "staff", "sys", "box")})
    x["lost"] = r["lab"] != "right"
    x["now_right"] = x["wpitch"] == r["his"]
    # the first wrong value on the route
    if x["lpos"] is not None:
        x["fork"] = "ledger count" + ("" if x["lpos"] != x["hpos"] else " right") + (" / box row %s" % ("right" if x["gpos"] == x["hpos"] else "wrong"))
    else:
        x["fork"] = "box row " + ("right" if x["gpos"] == x["hpos"] else "wrong")
    rows.append(x)

json.dump(rows, open(sys.argv[1].replace(".json", ".routes.json"), "w"), default=str)
for pl in ("fs", "bra"):
    R = [x for x in rows if x["pl"] == pl]
    print("==", pl, "rows", len(R), "lost", sum(x["lost"] for x in R), "lost written his today", sum(x["lost"] and x["now_right"] for x in R),
          "right written other today", sum((not x["lost"]) and not x["now_right"] for x in R))
    c = collections.defaultdict(lambda: [0, 0])
    for x in R:
        c[x["rt"]][0 if x["lost"] else 1] += 1
    print(" route: lost | right")
    for k, (l, ri) in sorted(c.items(), key=lambda t: -t[1][0] * 1000 - t[1][1]):
        print("   %-70s %3d | %4d" % (k, l, ri))
    c = collections.defaultdict(lambda: [0, 0])
    for x in R:
        c[(x["rt"].split(":")[0], x["fork"])][0 if x["lost"] else 1] += 1
    print(" stage+fork: lost | right")
    for k, (l, ri) in sorted(c.items()):
        print("   %-70s %3d | %4d" % (k, l, ri))
if LIST:
    for x in sorted(rows, key=lambda x: (x["pl"], x["page"], x["where"])):
        if x["lost"]:
            print("%-3s p%d %-22s %-5s %-5s his %-4s(%3s) geo %3s ink %3s led %4s w %-4s blue %-5s %-55s | %s | fin %s %s" % (
                x["pl"], x["page"], x["where"], x["kind"][:5], x["side"], x["his"], x["hpos"], x["gpos"], x["ipos"],
                x["lpos"], x["wpitch"], x["blue"], x["rt"][:55], x["pitch_reason"], x["fin"], (x["fin_why"] or "")[:30]))
