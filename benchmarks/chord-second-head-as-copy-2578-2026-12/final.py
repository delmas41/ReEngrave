"""ROADMAP 2.578 -- the per-reason table: for each box refused as a duplicate (two adjudicator reasons) or dropped as a mark-group member at EXPORT,
against Sean's bar truth.  A box is a TRUE COPY when every truth note its ink covers is also covered by the box it was kept for (or its mark group's
written member) and none of them is lost; it is a NOTE THROWN OUT when it covers a lost truth note the keeper does not; the LOST NOTE IN BOTH covers are
the 'tall box over two heads' cases.   python3 final.py trace.json"""
import collections, json, sys
R = json.load(open(sys.argv[1])); B = {b["subj"]: b for b in R["boxes"]}; T = R["truth"]
cov = collections.defaultdict(set)
for i, n in enumerate(T):
    for s in n["boxes"]: cov[s].add(i)
mgm = collections.defaultdict(list)
for b in R["boxes"]:
    if b["mg"]: mgm[b["mg"]].append(b)
def label(b, keepers):
    NR = cov[b["subj"]]; NK = set().union(*[cov[k["subj"]] for k in keepers]) if keepers else set()
    ex = NR - NK
    lost_ex = [i for i in ex if T[i]["verdict"] == "unread"]
    lost_both = [i for i in NR & NK if T[i]["verdict"] == "unread"]
    kw = [k for k in keepers if k["fate"] == "written"]
    if lost_ex: return "NOTE_THROWN_OUT", lost_ex
    if lost_both: return "both_boxes_over_a_lost_note(tall box over two heads)", lost_both
    if not kw: return "keeper_not_written", []
    if ex: return "copy_but_covers_a_note_written_from_another_box", list(ex)
    return "true_copy", []
rows = []
for b in R["boxes"]:
    if b["fate"] == "refused" and b["why"] in ("notehead_is_a_duplicate_box", "stacked_head_duplicate"):
        ks = [B[b["dup_of"]]] if b.get("dup_of") in B else []
    elif b["fate"] == "mark_group_dup":
        ks = [m for m in mgm[b["mg"]] if m["subj"] != b["subj"] and m["fate"] == "written"]
    elif b["fate"] == "kept_not_written":
        ks = []
    else: continue
    lab, ns = label(b, ks)
    dp = None
    if ks and b["pos"] is not None and ks[0]["pos"] is not None: dp = round(abs(b["pos"] - ks[0]["pos"]), 2)
    rows.append(dict(plate=b["plate"], page=b["page"], reason=b["why"] if b["fate"] == "refused" else b["fate"], subj=b["subj"], label=lab, dpos=dp, h=round((b["box"][3] - b["box"][1]) / b["u"], 2),
                     lost=[T[i]["where"] + " " + T[i]["pitch"] + (" (hollow)" if T[i]["hollow"] else "") for i in ns], keeper_fate=[k["fate"] for k in ks]))
c = collections.Counter((r["reason"], r["plate"], r["label"]) for r in rows)
for k, n in sorted(c.items()): print(n, k)
print("--- the lost notes named")
for r in rows:
    if r["lost"]: print(r["reason"], r["plate"], r["subj"], r["label"], r["lost"], "dpos", r["dpos"], "h", r["h"], r["keeper_fate"])
print("--- dpos (the reader's own line/space of the box minus its keeper's, steps) by label, dup + mark-group boxes with a written keeper")
for lab in sorted({r["label"] for r in rows}):
    v = sorted(r["dpos"] for r in rows if r["label"] == lab and r["dpos"] is not None)
    print("  ", lab, len(v), v)
json.dump(rows, open(sys.argv[1] + ".final.json", "w"), default=str, indent=0)
