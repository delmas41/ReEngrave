"""ROADMAP 2.592 -- the grouping. Reads ledger.json (lost rows + right rows) and writes summary.txt and groups.json:
(1) LAST STAGE ALIVE x kind, each cell hidden/marked; how much was read at GATHER and dropped later, and how much of it is hidden;
(2) groups by (stage, reason) pooled over kinds, largest first, with hidden counts and kinds;
(3) likenesses, each as share of the lost against share of the right, pooled and per kind.
    python3 analyze.py ledger.json OUT_DIR"""
import collections
import json
import os
import re
import sys

KCOL = ["note", "rest", "tie", "slur", "dynamic", "word", "hairpin", "other"]
STAGES = ["PAGE", "GATHER", "ADJUDICATE", "EXPORT", "DEPENDS", "TRUTH"]
WINDS = re.compile(r"flute|oboe|clarinet|bassoon|horn|trumpet|trombone|fag|kl|fl\.|ob\.|hr\.", re.I)
SENT = {
    ("PAGE", "no_box_ink_there"): "printed, and no box or reader ever filed it",
    ("PAGE", "no_reader"): "printed, and we have no reader for this kind (grace notes, player numbers, a2)",
    ("GATHER", "one_box_two_marks"): "a note with no box of its own: the box of the head beside it lies over its ink",
    ("GATHER", "read_refused_at_gather"): "seen by a reader and given up at GATHER (a word misread and refused, an arc never traced)",
    ("GATHER", "letters_miscounted"): "a dynamic whose letters touch: one box over two letters, or a letter boxed as another",
    ("GATHER", "extra_from_other_ink"): "something written where nothing of its kind is printed: another mark's ink read as this kind",
    ("GATHER", "no_box_ink_there"): "a hairpin whose ink touches another mark and is never read whole",
    ("ADJUDICATE", "decided_wrong"): "read, and decided to the wrong value: a head a step off, a wrong accidental, a tie bound as a slur",
    ("ADJUDICATE", "kept_value_open"): "an arc traced on the page, its binding to its notes left open (end unbound, system edge, a step between)",
    ("ADJUDICATE", "kept_not_written"): "a hairpin read; not bound or not written",
    ("ADJUDICATE", "letters_miscounted"): "a dynamic's boxes counted to the wrong letters (ff as fff, the f boxed twice)",
    ("ADJUDICATE", "given_to_other_staff"): "boxed and given to the staff above or below",
    ("ADJUDICATE", "box_refused_as_other_mark"): "boxed, then refused because its ink is counted as part of another mark",
    ("EXPORT", "written_at_other_beat"): "written, but at another beat of its bar: the bar's time slid",
    ("EXPORT", "kept_value_open"): "kept as a note to the end, its length left open, dropped when the bar is written",
    ("EXPORT", "kept_not_written"): "kept and decided, then not written (its bar red or partial)",
    ("EXPORT", "box_refused_as_other_mark"): "kept, dropped at EXPORT as a copy of the head beside it",
    ("DEPENDS", "lost_with_its_note"): "itself read or readable, lost because the note it hangs on is lost or wrong",
    ("TRUTH", "truth_slip"): "his bar truth is the slip (already answered)",
}
READ_THEN_DROPPED = {"box_refused_as_other_mark", "box_refused_shape", "given_to_other_staff", "kept_value_open", "kept_not_written",
                     "written_at_other_beat", "read_refused_at_gather", "letters_miscounted", "decided_wrong"}


THEMES = {
    "T1": "TWO MARKS AT ONE PLACE: its ink is shared with, or boxed together with, another mark (touching heads, letters, a word, a hairpin on a slur)",
    "T2": "TIME: written at another beat, a rest or length that moves the bar's time",
    "T3": "AN ARC NOT TIED TO ITS NOTES: traced, but its ends not bound, bound to other heads, or written as the other kind",
    "T4": "THE SIGN BESIDE THE HEAD: the step right, the accidental not applied",
    "T5": "READ, THEN HELD OR REFUSED BY A RULE: a misread word refused, a value left open, a bar written red, given to the next staff",
    "T6": "NEVER SEEN AS ITSELF, OR NO READER FOR IT",
}


def theme(r):
    rs, k, loss = r["reason"], r["kind"], r.get("loss") or ""
    if rs in ("truth_slip", "lost_with_its_note"):
        return None
    if k in ("tie", "slur"):
        return "T3"
    if rs in ("written_at_other_beat",) or (k == "rest") or loss in ("rest or value", "note written as a rest"):
        return "T2"
    if loss == "note: accidental only":
        return "T4"
    if rs in ("one_box_two_marks", "letters_miscounted", "box_refused_as_other_mark", "extra_from_other_ink"):
        return "T1"
    if loss in ("note one step off", "note two or more steps off"):
        return "T1"
    if k == "hairpin" and rs == "no_box_ink_there":
        return "T1"
    if k == "word" and rs == "no_box_ink_there" and "touch" in r["why"] + "under":
        return "T1"
    if rs in ("no_box_ink_there", "no_reader"):
        return "T6"
    return "T5"


def kcol(k):
    return k if k in KCOL else "other"


def hid(r):
    return r.get("seen") == "hidden"


def pct(a, b):
    return "%d%%" % round(100.0 * a / b) if b else "-"


def main(path, outdir):
    d = json.load(open(path))
    L, R = d["lost"], d["right"]
    out = []
    P = out.append
    roots = [r for r in L if r["reason"] != "lost_with_its_note"]
    P("2.592 THE ONE LEDGER -- Litolff p2, p3, Brahms p1 on today's main; %d wrong or unread items (%d first losses, %d hang on another),"
      " %d items right" % (len(L), len(roots), len(L) - len(roots), len(R)))
    P("HIDDEN = nothing in the file marks it (plain in an unmarked bar); marked = in a red or blue bar, or blue.")
    P("")
    # (1) stage x kind
    P("(1) LAST STAGE ALIVE x KIND -- every row; cell = total (hidden)")
    P("%-11s" % "stage" + "".join("%13s" % k for k in KCOL) + "%13s" % "all")
    for st in STAGES:
        cells = []
        for k in KCOL:
            rows = [r for r in L if r["last_stage"] == st and kcol(r["kind"]) == k]
            cells.append("%d (%d)" % (len(rows), sum(map(hid, rows))) if rows else "-")
        rows = [r for r in L if r["last_stage"] == st]
        P("%-11s" % st + "".join("%13s" % c for c in cells) + "%13s" % ("%d (%d)" % (len(rows), sum(map(hid, rows)))))
    cells = ["%d (%d)" % (len([r for r in L if kcol(r["kind"]) == k]), sum(hid(r) for r in L if kcol(r["kind"]) == k)) for k in KCOL]
    P("%-11s" % "all" + "".join("%13s" % c for c in cells) + "%13s" % ("%d (%d)" % (len(L), sum(map(hid, L)))))
    P("of which WRITTEN WRONG (not lost): %d (%d hidden); of the rest UNWRITTEN %d (%d hidden)" % (
        sum(1 for r in L if r.get("written_wrong")), sum(1 for r in L if r.get("written_wrong") and hid(r)),
        sum(1 for r in L if not r.get("written_wrong")), sum(1 for r in L if not r.get("written_wrong") and hid(r))))
    rtd = [r for r in roots if r["reason"] in READ_THEN_DROPPED]
    P("READ AT GATHER, THEN DROPPED OR TURNED WRONG LATER (first losses): %d of %d (%s); hidden %d. By stage where it went: %s" % (
        len(rtd), len(roots), pct(len(rtd), len(roots)), sum(map(hid, rtd)),
        dict(collections.Counter(r["last_stage"] for r in rtd))))
    nev = [r for r in roots if r["reason"] in ("no_box_ink_there", "no_reader", "one_box_two_marks")]
    P("NEVER READ AS ITSELF (first losses): %d (hidden %d); extras written from other ink %d; truth slips %d" % (
        len(nev), sum(map(hid, nev)), sum(1 for r in roots if r["reason"] == "extra_from_other_ink"),
        sum(1 for r in roots if r["reason"] == "truth_slip")))
    P("")
    # (2) groups
    P("(2) GROUPS BY (STAGE, REASON), pooled over kinds, largest first -- first losses only (the %d that hang on another are a group of"
      " their own, last)" % (len(L) - len(roots)))
    grp = collections.defaultdict(list)
    for r in L:
        grp[(r["last_stage"], r["reason"])].append(r)
    groups = []
    for (st, rs), rows in sorted(grp.items(), key=lambda kv: (kv[0][1] == "lost_with_its_note", -len(kv[1]))):
        kinds = collections.Counter(r["kind"] for r in rows)
        g = dict(stage=st, reason=rs, n=len(rows), hidden=sum(map(hid, rows)), kinds=dict(kinds.most_common()),
                 sentence=SENT.get((st, rs), rs), pages=dict(collections.Counter("%s p%d" % (r["plate"], r["page"]) for r in rows)),
                 items=["%s p%d %s %s %s" % (r["plate"], r["page"], r["where"], r["bt_kind"], r["sub"]) for r in rows])
        groups.append(g)
        P("%4d (hidden %3d)  %-10s %-26s %s" % (len(rows), g["hidden"], st, rs, g["sentence"]))
        P("      kinds: %s" % ", ".join("%s %d" % kv for kv in kinds.most_common()))
    P("")
    # hangs-on roots (L3)
    dep = [r for r in L if r["reason"] == "lost_with_its_note"]
    rootc = collections.Counter(json.dumps(r["hangs_on"]) for r in dep if r.get("hangs_on"))
    P("(L3) %d items hang on %d roots (%.1f each); the roots' kinds: %s; of the dependents hidden %d" % (
        len(dep), len(rootc), len(dep) / max(1, len(rootc)), dict(collections.Counter(json.loads(k)[0] for k in rootc)), sum(map(hid, dep))))
    P("     dependents by kind: %s" % dict(collections.Counter(r["kind"] for r in dep).most_common()))
    P("")
    P("(2b) WHAT THE GROUPS SHARE -- the same first losses folded into six likenesses across kinds (OURS; rule in theme()):")
    for r in L:
        r["theme"] = theme(r) if r["reason"] != "lost_with_its_note" else None
    th = collections.defaultdict(list)
    for r in roots:
        if r.get("theme"):
            th[r["theme"]].append(r)
    for t, rows in sorted(th.items(), key=lambda kv: -len(kv[1])):
        P("%4d (hidden %3d)  %s  %s" % (len(rows), sum(map(hid, rows)), t, THEMES[t]))
        P("      kinds: %s; stages: %s" % (", ".join("%s %d" % kv for kv in collections.Counter(r["kind"] for r in rows).most_common()),
                                           dict(collections.Counter(r["last_stage"] for r in rows))))
    rootth = {}
    for r in roots:
        rootth[json.dumps(r.get("root"))] = r.get("theme")
    dth = collections.Counter(rootth.get(json.dumps(r.get("hangs_on")), "?") for r in L if r["reason"] == "lost_with_its_note")
    P("     the %d items that hang on another, by their root's likeness: %s" % (sum(dth.values()), dict(dth.most_common())))
    P("")
    # (3) likenesses
    P("(3) LIKENESSES -- share of the LOST (first losses, truth slips out) against share of the RIGHT, same measure, same window")
    Lr = [r for r in roots if r["reason"] != "truth_slip" and r.get("window")]
    Rr = [r for r in R if r.get("window")]
    cell_shift = set()
    for r in L:
        if r.get("via") == "shifted":
            cell_shift.add((r["plate"], r["page"], r["system"], r["staff"], r["cell"]))
    pair_extra = set()
    for r in L:
        if r["verdict"] == "wrong" and (r.get("truth") in ("none", "", None) or r["bt_kind"] == "extra"):
            pair_extra.add((r["plate"], r["page"], r["system"], r["cell"], r["kind"], r.get("beat")))
    tests = [
        ("L1 another kind's box over its place", lambda r: bool(r.get("other_boxes"))),
        ("L1b a refused box over its place", lambda r: (r.get("other_refused") or 0) > 0 or any(b.get("refused") for b in r.get("own_boxes") or [])),
        ("L1d (notes) another head's box within one step of it (a second, a stacked pair)",
         lambda r: any(c.startswith("notehead") for c in r.get("other_boxes") or []) if r["kind"] == "note" else None),
        ("L1e (marks) its own ink runs into another mark (ink_join.py; measured only where a box exists)",
         lambda r: (r["ink_join_sp2"] > 0.3) if (r.get("ink_join_sp2") is not None and r["kind"] != "note") else None),
        ("L1c two or more boxes of its own kind there", lambda r: len(r.get("own_boxes") or []) >= 2),
        ("L4 an extra of its kind at the same beat on a neighbouring staff", lambda r: any(
            (r["plate"], r["page"], r["system"], r["cell"], r["kind"], r.get("beat")) in pair_extra and r["verdict"] == "unread" for _ in [0])),
        ("L5 in a bar whose time slid (a note of the bar written at another beat)",
         lambda r: (r["plate"], r["page"], r["system"], r["staff"], r["cell"]) in cell_shift),
        ("L6 a note inside the staff lines", lambda r: r.get("inside_staff") is True if r["kind"] == "note" else None),
        ("L7 two voices in his bar", lambda r: bool(r.get("two_voices_truth"))),
        ("L7b a wind or brass staff (two players on one staff)", lambda r: bool(WINDS.search(r.get("staff_name") or "") or WINDS.search(r.get("where") or ""))),
        ("    within 1.5 spaces of a barline", lambda r: bool(r.get("near_barline"))),
        ("    no ink in the window (the place we look is empty)", lambda r: not r.get("ink_present")),
    ]
    like = []
    P("%-70s %12s %12s   per kind (lost / right)" % ("likeness", "lost", "right"))
    for name, f in tests:
        def share(rows):
            v = [f(r) for r in rows]
            v = [x for x in v if x is not None]
            return sum(1 for x in v if x), len(v)
        a, an = share(Lr)
        b, bn = share(Rr)
        per = []
        for k in KCOL:
            la, lan = share([r for r in Lr if kcol(r["kind"]) == k])
            rb, rbn = share([r for r in Rr if kcol(r["kind"]) == k])
            if lan:
                per.append("%s %s/%s" % (k, pct(la, lan), pct(rb, rbn)))
        P("%-70s %5s %4s/%-3d %5s %4s/%-4d   %s" % (name, pct(a, an), a, an, pct(b, bn), b, bn, "; ".join(per)))
        like.append(dict(name=name.strip(), lost=[a, an], right=[b, bn], per_kind=per))
    P("")
    P("HIDDEN by group (first losses): " + "; ".join("%s/%s %d of %d" % (g["stage"], g["reason"], g["hidden"], g["n"]) for g in groups if g["hidden"]))
    sc = d.get("seed_check") or []
    P("")
    P("SEEDS: %d rows take another lane's per-item trace (2.587 dynamics, 2.588 words, 2.589 hairpins); the record trace gives the same"
      " reason for %d, the same 'was it read' answer for %d" % (len(sc), sum(1 for s in sc if s["seed"][1] == s["record"][1]),
                                                                  sum(1 for s in sc if (s["seed"][1] in ("no_box_ink_there", "no_reader")) == (s["record"][1] in ("no_box_ink_there", "no_reader")))))
    open(os.path.join(outdir, "summary.txt"), "w").write("\n".join(out) + "\n")
    json.dump(dict(groups=groups, likenesses=like, themes=THEMES,
                   theme_items={t: ["%s p%d %s %s %s" % (r["plate"], r["page"], r["where"], r["bt_kind"], r["sub"]) for r in rows] for t, rows in th.items()}), open(os.path.join(outdir, "groups.json"), "w"), indent=1)
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
