"""ROADMAP 2.468: per-label right/wrong of BLUE notes and rests on Sean's answered bars (reads board.py's --json).
  python3 labels.py out/board-litolff-p2.json out/board-litolff-p3.json ...   (one plate per call is typical)
A blue note is RIGHT when its pitch AND its value match the truth at that onset; WRONG otherwise (a wrong pitch, a wrong value, or a note
the truth does not have = extra). Per label also pitch-only and value-only splits (a label that guessed a duration is judged
by value, a pitch / accidental / key label by pitch)."""
import json
import sys
from collections import Counter, defaultdict

PITCH_Q = {"pitch", "accidental"}


def load(paths):
    recs, bres, fam = [], [], {}
    for p in paths:
        d = json.load(open(p))
        recs += d["records"]
        bres += d["method_b"]
        fam.update(d.get("family") or {})
    return recs, bres, fam


def per_note_a(recs):
    """Group A's records into one verdict per written blue note (info.rg), reading pitch / value / rest / extra outcomes."""
    notes = {}
    for r in recs:
        inf = r["info"] or {}
        if not inf.get("blue"):
            continue
        k = (inf.get("rg"), r["place"], r["t"])
        n = notes.setdefault(k, dict(info=inf, pitch=None, value=None, rest=None, extra=False, place=r["place"], t=r["t"]))
        if r["kind"] in ("pitch", "value", "rest"):
            n[r["kind"]] = r["outcome"]
        elif r["kind"] == "extra":
            n["extra"] = True
    return notes


def verdict(n):
    if n["extra"]:
        return "wrong"
    if n["rest"] is not None:
        return n["rest"] if n["rest"] in ("right", "wrong") else "unread"
    if n["pitch"] == "wrong" or n["value"] == "wrong":
        return "wrong"
    if n["pitch"] == "right" and n["value"] == "right":
        return "right"
    return "unread"


def main(paths):
    recs, bres, fam = load(paths)
    notes = per_note_a(recs)
    lab = defaultdict(Counter)
    for n in notes.values():
        v = verdict(n)
        r = n["info"]["rule"] or "NO_GUESS_JSON"
        lab[r][v] += 1
        lab[r]["pitch_" + str(n["pitch"])] += 1
        lab[r]["value_" + str(n["value"])] += 1
    # method B
    labB = defaultdict(Counter)
    for b in bres:
        inf = b["info"]
        if not inf.get("blue"):
            continue
        labB[inf["rule"] or "NO_GUESS_JSON"]["right" if b["res"] == "right" else "wrong"] += 1
    print("per label (A: truth-driven by part+measure; B: written-driven by glyph cell)  right/wrong/not-covered")
    rows = sorted(lab, key=lambda r: -sum(v for k, v in lab[r].items() if k in ("right", "wrong", "unread")))
    for r in rows:
        c = lab[r]
        b = labB.get(r, Counter())
        print("  %-42s A right %3d wrong %3d unread %2d | pitch r/w %3d/%3d value r/w %3d/%3d | B right %3d wrong %3d" % (
            r, c["right"], c["wrong"], c["unread"], c["pitch_right"], c["pitch_wrong"], c["value_right"], c["value_wrong"],
            b["right"], b["wrong"]))
    dis = [r for r in rows if (lab[r]["right"], lab[r]["wrong"]) != (labB[r]["right"], labB[r]["wrong"])]
    print("A/B disagree on labels:", dis)
    # also-labels on wrong blue notes
    # accidental_family by type and by margin
    print("accidental_family by printed type (chosen) and margin:")
    byt = defaultdict(Counter)
    bym = []
    ambiguous = Counter()
    for n in notes.values():
        i = n["info"]
        if i["rule"] != "accidental_family":
            continue
        v = verdict(n)
        t = i["chosen"]
        byt[t][v] += 1
        bym.append(((i.get("g0") or {}).get("margin"), t, v))
    for t, c in sorted(byt.items(), key=lambda x: str(x[0])):
        print("   %-8s right %3d wrong %3d unread %3d" % (t, c["right"], c["wrong"], c["unread"]))
    bym = [x for x in bym if not isinstance(x[0], tuple)]
    ms = [m for m, _, _ in bym if m is not None]
    print("   margins filed: %d of %d" % (len(ms), len(bym)))
    for lo, hi in ((None, 0.0), (0.0, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, 99)):
        c = Counter(v for m, t, v in bym if m is not None and (lo is None or m >= lo) and m < hi)
        print("   margin [%s,%s): right %d wrong %d unread %d" % (lo, hi, c["right"], c["wrong"], c["unread"]))
    c = Counter(v for m, t, v in bym if m is None)
    print("   margin None: right %d wrong %d unread %d" % (c["right"], c["wrong"], c["unread"]))
    # the wrong blue notes, listed
    print("wrong blue notes:")
    for n in notes.values():
        if verdict(n) == "wrong":
            i = n["info"]
            print("   %s t=%s [%s%s] pitch=%s value=%s extra=%s" % (n["place"], n["t"], i["rule"], "+" + ",".join(i["also"]) if i["also"] else "",
                                                                   n["pitch"], n["value"], n["extra"]))
    # also-label census on judged notes
    al = Counter()
    for n in notes.values():
        for a in n["info"]["also"]:
            al[(n["info"]["rule"], a)] += 1
    print("first->also pairs on judged blue notes:", al.most_common(8))


if __name__ == "__main__":
    main(sys.argv[1:])
