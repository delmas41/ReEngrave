"""ROADMAP 2.563 -- the grouping of ledger.json: (i) where each lost mark died (LAST ALIVE x KILLER), (ii) each likeness counted on the
LOST marks and on the marks READ RIGHT on the same pages, per plate. Writes summary.txt and groups.json beside the ledger.

    python3 analyze.py DIR"""
import collections
import json
import re
import sys


def killer_word(r):
    k = r["killer"]
    if r["last_alive"].startswith("EXPORT (written"):
        return "written at another beat (the bar's time slid)"
    if r["last_alive"].startswith("never"):
        return "no box drawn (ink there)" if "ink" in r["last_alive"] else "no ink found"
    if r["last_alive"].startswith("GATHER (its ink"):
        return "its ink inside a box written as another mark"
    if r["last_alive"].startswith("GATHER (an unboxed"):
        return "only an unboxed / page reader touched it"
    m = re.match(r"(\w+) (refused it|gave it to)[^:]*: (.*)", k)
    if m and "refused" in m.group(2):
        return "box refused: %s" % m.group(3)
    if "gave it to" in k:
        return "box given to another staff (%s)" % (k.split("(")[-1].rstrip(")"))
    if k.startswith("EXPORT"):
        if "dropped head" in k or "value_narrowed" in k or "duration_narrowed" in k:
            return "kept, value not decided, dropped at export"
        if "no bar reason" in k:
            return "kept, not written (no reason filed)"
        return "kept, bar not written: " + k.split(": ", 2)[-1][:50]
    return k[:60]


OWN_CATS = {"note": ("notehead",), "rest": ("rest",)}
OTHER_KIND = ("rest", "notehead", "dynamic", "flag", "arpeggiato", "clef", "accidental", "key", "fermata", "artic", "augmentationDot",
              "timeSig")


def feats(r):
    i = r.get("ink") or {}
    f = {}
    if not i.get("ink_present", True) and "gap_other_sp" not in i:
        return None
    note = r["kind"] == "note"
    f["H1 crowded (ink touches, or within 1/4 space of, other ink)"] = bool(i.get("crowded"))
    f["H1a touches other ink (joined)"] = (i.get("joined_sp2") or 0) >= 0.05
    f["H1b another mark within 1/4 space"] = (i.get("gap_other_sp") or 9) <= 0.25
    f["H2 a refused box lies over its ink"] = bool(r.get("refused_boxes_over_ink"))
    oth = [o for o in r.get("other_boxes_over_ink") or [] if not o.startswith(("ledgerLine", "slur", "tie", "beam", "stem"))]
    own = "notehead" if note else "rest"
    f["H3 a box of another kind over its ink"] = any(not o.startswith(own) for o in oth)
    f["H3b a second box of its own kind over its ink"] = any(o.startswith(own) for o in oth)
    f["H123 ANY other box (any kind, any status) over its ink"] = bool(oth)
    gl, gr = i.get("gap_bar_left_sp"), i.get("gap_bar_right_sp")
    f["H4 within 1 space of a barline"] = (gl is not None and gl <= 1.0) or (gr is not None and gr <= 1.0)
    f["H4b clef/key/meter sign in the bar before it or near"] = bool(i.get("clef_key_meter_near"))
    f["H4c its ink crosses a bar-crop edge"] = (i.get("crops") or 1) > 1
    f["H4d a neighbouring bar has an extra mark"] = bool(r.get("neighbour_bar_has_extra"))
    f["H5 its own ink in 2+ pieces (broken)"] = (i.get("pieces_in_box") or 1) >= 2
    f["H5b stroke 2 px or thinner"] = (i.get("stroke_px") or 9) <= 2
    f["H6 two voices in the bar"] = bool(r.get("two_voices_in_bar"))
    f["H6b a wind/brass staff (two players)"] = r.get("staff_kind") in ("woodwind", "brass")
    f["first in its bar"] = r.get("place_in_bar") == "first"
    f["last in its bar"] = r.get("place_in_bar") == "last"
    f["short value (eighth or less)"] = (r.get("value_q") or 9) <= 0.5
    if note:
        f["note on ledger lines"] = (i.get("ledger_lines") or 0) >= 1
        f["note in a chord"] = bool(r.get("chord"))
        f["note with a second beside it"] = bool(r.get("second_mate"))
        f["note in unison with a mate"] = bool(r.get("unison_mate"))
    return f


def share(rows, name):
    xs = [feats(r) for r in rows]
    xs = [x for x in xs if x is not None and name in x]
    if not xs:
        return 0, 0
    return sum(1 for x in xs if x[name]), len(xs)


def main(d):
    D = json.load(open(d + "/ledger.json"))
    lost_all = D["lost"]
    lost = [r for r in lost_all if not r.get("written_elsewhere")]
    read = D["read"]
    out = []
    P = out.append
    P("POPULATION (bar_truth: pitch or rest with nothing written at its place)")
    for pl, pg in (("litolff", 2), ("litolff", 3), ("brahms", 1)):
        a = [r for r in lost_all if r["plate"] == pl and r["page"] == pg]
        b = [r for r in a if r.get("written_elsewhere")]
        P("  %s p%d: %d (notes %d, rests %d); of them written at another beat of the bar %d -> LOST %d" % (
            pl, pg, len(a), sum(r["kind"] == "note" for r in a), sum(r["kind"] == "rest" for r in a), len(b), len(a) - len(b)))
    P("  READ RIGHT on the same pages (every one, the comparison side): %d (litolff %d, brahms %d)" % (
        len(read), sum(r["plate"] == "litolff" for r in read), sum(r["plate"] == "brahms" for r in read)))
    P("")
    P("(i) WHERE IT DIED: LAST ALIVE x KILLER (the %d lost; the written-at-another-beat apart)" % len(lost))
    c = collections.Counter((r["last_alive"].split(" (")[0], killer_word(r)) for r in lost)
    for (la, k), n in c.most_common():
        pl = collections.Counter(r["plate"] for r in lost if r["last_alive"].split(" (")[0] == la and killer_word(r) == k)
        P("  %-10s %-62s %2d  (L %d, B %d)" % (la, k[:62], n, pl["litolff"], pl["brahms"]))
    boxed = sum(1 for r in lost if r.get("had_box"))
    under = sum(1 for r in lost if r["last_alive"].startswith("GATHER (its ink"))
    P("  had a box of its own kind at GATHER: %d of %d (%d%%); ink inside a box written as another mark: %d; no box with ink: %d" % (
        boxed, len(lost), round(100 * boxed / max(1, len(lost))), under, sum(1 for r in lost if r["last_alive"].startswith("never"))))
    P("  kept as a note or rest through ADJUDICATE..INFER and lost at EXPORT: %d" % sum(1 for r in lost if r["last_alive"].startswith("INFER")))
    P("")
    P("(ii) LIKENESS: share of LOST that have it against share of READ RIGHT that have it, per plate (lost n/N vs read n/N)")
    names = list(feats(read[0]).keys()) + ["note on ledger lines", "note in a chord", "note with a second beside it", "note in unison with a mate"]
    names = list(dict.fromkeys(names))
    res = {}
    for nm in names:
        line = []
        rr = {}
        for pl in ("litolff", "brahms", None):
            L_ = [r for r in lost if pl is None or r["plate"] == pl]
            R_ = [r for r in read if pl is None or r["plate"] == pl]
            a, A = share(L_, nm)
            b, B = share(R_, nm)
            rr[pl or "both"] = (a, A, b, B)
            line.append("%s %2d/%-2d=%3.0f%% vs %4d/%-4d=%3.0f%%" % ((pl or "both")[:3], a, A, 100 * a / max(1, A), b, B, 100 * b / max(1, B)))
        res[nm] = rr
        P("  %-55s | %s" % (nm[:55], " | ".join(line)))
    P("")
    P("same, by kind (both plates): notes and rests apart")
    for kind in ("note", "rest"):
        for nm in names:
            L_ = [r for r in lost if r["kind"] == kind]
            R_ = [r for r in read if r["kind"] == kind]
            a, A = share(L_, nm)
            b, B = share(R_, nm)
            if A:
                P("  %-4s %-55s %2d/%-2d=%3.0f%%  vs %4d/%-4d=%3.0f%%  ratio %s" % (kind, nm[:55], a, A, 100 * a / A, b, B, 100 * b / max(1, B),
                                                                                  "%.1f" % ((a / A) / (b / B)) if b else "inf"))
    P("")
    P("same, LOST WITH THEIR OWN BOX ONLY (their ink box is the box's ink, as on the read side) against all read")
    lb = [r for r in lost if r.get("had_box")]
    for nm in names:
        a, A = share(lb, nm)
        b, B = share(read, nm)
        if A:
            P("  %-55s %2d/%-2d=%3.0f%%  vs %4d/%-4d=%3.0f%%" % (nm[:55], a, A, 100 * a / A, b, B, 100 * b / max(1, B)))
    import statistics
    for pl in ("litolff", "brahms"):
        for kind in ("note", "rest"):
            sl = [r["ink"]["stroke_px"] for r in lost if r["plate"] == pl and r["kind"] == kind and (r.get("ink") or {}).get("stroke_px")]
            sr = [r["ink"]["stroke_px"] for r in read if r["plate"] == pl and r["kind"] == kind and (r.get("ink") or {}).get("stroke_px")]
            pp = [r["ink"]["px_per_space"] for r in read if r["plate"] == pl and (r.get("ink") or {}).get("px_per_space")]
            if sl and sr:
                P("  stroke (median shorter run, px) %s %s: lost %.1f (n %d) vs read %.1f (n %d); print size %.1f px a space" % (
                    pl, kind, statistics.median(sl), len(sl), statistics.median(sr), len(sr), statistics.median(pp)))
    open(d + "/summary.txt", "w").write("\n".join(out) + "\n")
    json.dump(dict(likeness=res), open(d + "/groups.json", "w"), indent=1)
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
