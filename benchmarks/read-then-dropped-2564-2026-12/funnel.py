"""ROADMAP 2.564 -- the funnel: every notehead and rest candidate the record ever held, followed to the written file.

    python3 funnel.py OUTDIR            (OUTDIR holds extract.py's funnel.pkl + slices/ and export_all.sh's exp/s<N>.json)

Writes OUTDIR/funnel.json (small: the step counts per staff kind, the rules ranked, the three facts, the neighbour-bar
check) and OUTDIR/candidates.jsonl (one line per candidate: its place, box, the step it left at and the rule).

A CANDIDATE is one of:
  head box      a NOTEHEAD_CLASS row (a detector box, or a head an ink reader proposed: `source` stem_end_head,
                dyad_head_rescue, chord_head_ring; or a detector_view box)
  rest box      a REST row (detector or detector_view)
  rest ink      an `unboxed_rest_shape` cluster (the unboxed-rest reader), EXCEPT the ones it itself says are a box's
                ink (`already_read_as_a_glyph`: the same mark as a box, counted once, under the box)
  bar rest      a whole rest the empty-bar search found (`empty_bar_whole_rest` decided)
  not drawn     ink a GATHER rescue reader looked at and filed no box for (`glyph_box` abstentions of the stem-end head,
                low-confidence and detector-view rescues): counted beside the funnel, step 0

The step a candidate leaves at comes from the EXPORTER's own fate for it (`_place_notes`' `fates`, the real export of a
two-page slice; no rule copy), read in the exporter's own order, and the written file (`<note rg=key>`): written plain,
written blue (a guess), written inside a red bar, or not written. A candidate the exporter never saw is placed by its
record verdict (rest ink refused by `unboxed_ink_is_a_rest`).
"""
import collections
import glob
import json
import os
import pickle
import random
import sys

STEPS = ["1 drawn", "2 kept by the page claims", "3 owned by a staff", "4 decided a note or rest",
         "5 given a pitch and a value", "6 placed in a voice and a written bar", "7 written"]

# another mark kind took the ink (page-wide claim or a named other-mark refusal)
OTHER_MARK = ("claimed_by", "claim_narrowed", "on_a_dynamic_letter", "is_a_beam_piece", "is_an_arc_tail",
              "tremolo_slash", "rest_on_a_dynamic_letter", "rest_is_an_accidentals_ink", "is_a_rest_shape",
              "on_a_rest", "letter", "is_a_key", "is_a_clef", "rest_holds_a_stem", "rest_has_a_stem")
STAFF = ("owned_by_another_staff", "belongs_to_a_nearer_staff", "rest_outside_its_staff", "owner_not_read",
         "staff_not_identified", "owner_staff_has_no_measures", "cell_past_the_last_bar", "relocation_")
VALUE = ("no_pitch", "duration_", "rest_duration_", "written_value_fits_no_note", "chord_value_undecided",
         "relocation_value_disagrees")
DUP = ("duplicate", "mark_group_duplicate")


def step_of(fate):
    f = fate or ""
    tail = f.split(":", 1)[1] if ":" in f else f
    if f in ("written", "written_relocated"):
        return 7
    if any(f.startswith(v) for v in VALUE):
        return 5
    if f.startswith("relocation_value"):
        return 5
    if any(tail.startswith(s) or f.startswith(s) for s in STAFF):
        return 3
    if any(o in tail for o in OTHER_MARK):
        return 2
    if f.startswith(("not_a_notehead:", "not_a_rest:", "unread:", "ink_")) or f == "ink_is_a_whole_rest":
        return 4
    if f == "mark_group_duplicate":
        return 6
    return 6        # a placement plan's named refusal (voice / bar)


def rule_words(fate):
    """The rule in a musician's words (ours), by the exporter's reason word."""
    f = fate or ""
    W = {
        "owned_by_another_staff": "a head of the staff above or below seen again in this staff's crop",
        "not_a_notehead:clipped_fragment": "a piece of a head cut by the crop edge",
        "not_a_notehead:claimed_by:page_claim": "ink the page-wide pass gave to another mark",
        "not_a_notehead:stacked_head_duplicate": "a second box on a head already boxed (stacked)",
        "not_a_notehead:notehead_is_a_duplicate_box": "a second box on one head",
        "not_a_rest:rest_is_a_duplicate_box": "a second box on one rest",
        "mark_group_duplicate": "the same mark boxed twice, the other written",
        "not_a_rest:rest_has_a_stem": "a 'rest' with a stem through it is a note's stem",
        "not_a_notehead:claimed_by:barline": "ink of a barline",
        "not_a_rest:rest_clipped_by_crop": "a rest cut by the crop edge",
        "not_a_notehead:claimed_by:rest": "ink a rest already holds",
        "duration_narrowed": "a note whose value is one of two and nothing chose",
        "duration_abstained": "a note whose value nobody read",
        "not_a_notehead:on_a_dynamic_letter": "a letter of a dynamic (f, p, s)",
        "not_a_rest:rest_outside_its_staff": "a rest outside its staff's lines",
        "not_a_notehead:is_a_beam_piece": "a piece of a beam",
        "not_a_notehead:claimed_by:accidental": "ink of an accidental",
        "not_a_notehead:taller_than_a_head": "a box taller than a head",
        "ink_is_a_whole_rest": "a 'head' that is a whole rest's block",
        "no_pitch": "a head with no pitch read",
        "chord_value_undecided": "a chord whose notes' values disagree",
        "not_a_notehead:stem_end_ink_unladdered": "ink at a stem end with no ledger lines to place it",
    }
    return W.get(f, f)


def ov(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    if inter <= 0:
        return 0.0
    m = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
    return inter / m if m > 0 else 0.0


def main(od):
    D = pickle.load(open(os.path.join(od, "funnel.pkl"), "rb"))
    K = D["kept"]

    def final(rows):
        sup = {r.get("supersedes") for r in rows if r.get("supersedes")}
        out = {}
        for r in rows:
            if r["id"] not in sup:
                out[r["subject"]] = r
        return out
    box = {r["subject"]: r for r in K["glyph_box"]}
    cellbox = {r["subject"]: [float(x) for x in r["value"]] for r in K["cell_box"]}
    css = {}       # staff spacing in PAGE px, per staff (cell_staff_space is in the cell's canonical units, not page px)
    for fn in glob.glob(os.path.join(od, "slices", "p*.observations.jsonl")):
        with open(fn) as fh:
            for line in fh:
                if '"quantity":"staff_spacing"' in line:
                    r = json.loads(line)
                    css[r["subject"]] = float(r["value"])
    inst = final([r for r in K["instrument"] if r["_k"] == "v"])
    group = final(K["staff_group"])
    ub = final(K["unboxed_ink_is_a_rest"])
    ebr = final(K["empty_bar_whole_rest"])
    # staff kind: the named instrument's family; an unnamed staff in its system's LAST bracket group is taken as strings
    last_group = collections.defaultdict(int)
    for s, v in group.items():
        p = s.split("/")
        if isinstance(v.get("value"), int):
            last_group[(p[1], p[2])] = max(last_group[(p[1], p[2])], v["value"])

    def staff_kind(staff):
        v = inst.get(staff)
        if v and isinstance(v.get("value"), dict):
            fam = v["value"].get("family") or "?"
            return {"woodwind": "wind", "brass": "brass", "percussion": "timpani", "strings": "strings", "string": "strings"}.get(fam, fam)
        p = staff.split("/")
        g = (group.get(staff) or {}).get("value")
        if isinstance(g, int) and g == last_group[(p[1], p[2])]:
            return "strings"
        return "unnamed"
    # the export
    fates, notes, red, bars_red, bars_held = {}, {}, {}, [], []
    pages = []
    for fn in sorted(glob.glob(os.path.join(od, "exp", "s*.json")), key=lambda x: int(os.path.basename(x)[1:-5])):
        e = json.load(open(fn))
        pages += e["count_pages"]
        fates.update(e["fates"])
        notes.update(e["notes"])
        red.update(e["red_bar_glyphs"])
        if isinstance(e["red_bars"], list):
            bars_red += e["red_bars"]
        if isinstance(e["held_bars"], list):
            bars_held += e["held_bars"]
    pages = set(pages)

    def pg(k):
        return int(k.split("/")[1])
    cands = []

    def add(key, kind, cls, source, b):
        p = key.split("/")
        cell = "cell/%s/%s/%s/%s" % tuple(p[1:5])
        staff = "staff/%s/%s/%s" % tuple(p[1:4])
        cands.append({"key": key, "kind": kind, "cls": cls, "source": source, "box": b, "cell": cell, "staff": staff,
                      "page": int(p[1]), "staff_kind": staff_kind(staff)})
    for r in K["notehead_class"]:
        b = box.get(r["subject"])
        src = (b["detail"].get("source") if b else None) or (b["reader"] if b else "?")
        add(r["subject"], "head", r["value"], src, b["detail"]["bbox_page_px"] if b else None)
    for r in K["rest"]:
        b = box.get(r["subject"])
        src = (b["detail"].get("source") if b else None) or (b["reader"] if b else "?")
        add(r["subject"], "rest", r["value"], src, r["detail"].get("bbox_page_px"))
    dup_ink = 0
    for r in K["unboxed_rest_shape"]:
        v = ub.get(r["subject"])
        if v and v.get("reason") == "already_read_as_a_glyph":
            dup_ink += 1
            continue
        add(r["subject"], "rest ink", "unboxed", "unboxed_rest_reader", r["detail"].get("bbox_page_px"))
    for s, v in ebr.items():
        if v.get("outcome") == "decided" and v.get("value") is True:
            p = s.split("/")
            cb = cellbox.get(s)
            add("glyph/%s/%s/%s/%s/bar" % tuple(p[1:5]), "bar rest", "restWhole", "empty_bar_search", None)
            cands[-1]["key"] = s
            cands[-1]["box"] = cb
    cands = [c for c in cands if c["page"] in pages]
    # a whole rest the empty-bar search found where a REST BOX already stands in the bar is the same mark: counted once, as the box
    rest_box_cells = {c["cell"] for c in cands if c["kind"] == "rest"}
    bar_rest_same_as_box = sum(1 for c in cands if c["kind"] == "bar rest" and c["cell"] in rest_box_cells)
    cands = [c for c in cands if not (c["kind"] == "bar rest" and c["cell"] in rest_box_cells)]
    # each candidate's fate and step
    for c in cands:
        k = c["key"]
        f = fates.get(k)
        n = notes.get(k)
        if f is None and c["kind"] == "rest ink":
            v = ub.get(k) or {}
            if v.get("outcome") == "decided" and v.get("value") not in (False, None):
                f = "written" if n else "unboxed_rest_not_placed"
            else:
                f = "unboxed_ink:%s" % (v.get("reason") or "?")
        if f is None and c["kind"] == "bar rest":
            f = "written" if n else "bar_rest_not_placed"
        if f is None:
            f = "written" if n else "never_reached_export"
        if f.startswith("unboxed_ink:"):
            st = 2 if "claimed" in f else 4
        elif f in ("unboxed_rest_not_placed", "bar_rest_not_placed", "never_reached_export"):
            st = 6
        else:
            st = step_of(f)
        out = None
        if st == 7:
            if not n:
                st, f = 6, f + "->not_rendered(held bar or partial-bar gap)"
            elif k in red:
                out = "inside a red bar"
            elif "#1F6FEB" in n["colors"]:
                out = "written blue"
            else:
                out = "written plain"
        c["fate"], c["step"], c["outcome"] = f, st, out or "not written"
        c["duplicate"] = any(d in f for d in DUP)
    # ---- the three facts for every dropped candidate
    allbox = collections.defaultdict(list)       # page -> (box, class, key)
    for r in K["glyph_box"]:
        bp = r["detail"].get("bbox_page_px")
        if bp:
            allbox[pg(r["subject"])].append(([float(x) for x in bp], r["value"][0], r["subject"]))
    cand_by_key = {c["key"]: c for c in cands}
    want = {}
    for b in bars_red + bars_held:
        key = "cell/%s/%s/%s/%s" % (b["page"], b["system"], b["staff"], b["cell"])
        if b.get("want_quarters") is not None and b.get("counted_quarters") is not None:
            cq = b["counted_quarters"]
            cq = cq if isinstance(cq, list) else [cq]
            devs = [float(v) - float(b["want_quarters"]) for v in cq if v is not None]
            if not devs:
                continue
            if all(d <= 0 for d in devs) or all(d >= 0 for d in devs):
                want[key] = max(devs, key=abs)        # a bar's voices all short (or all over): its largest gap
            else:
                want[key] = None                      # one voice short, another over

    for c in cands:
        b = c["box"]
        c["overlap"] = None
        c["twin_written"] = False
        if b and c["kind"] != "bar rest":
            fam = "head" if c["kind"] == "head" else "rest"
            for ob, ocls, okey in allbox[c["page"]]:
                if okey == c["key"]:
                    continue
                oc = cand_by_key.get(okey)
                if oc is not None and oc["step"] == 7 and ("head" if oc["kind"] == "head" else "rest") == fam and ov(b, ob) >= 0.5:
                    c["twin_written"] = True
                    break
            best = None
            for ob, ocls, okey in allbox[c["page"]]:
                if okey == c["key"] or ocls in ("staff", "brace", "bracket"):
                    continue
                o = ov(b, ob)
                if o >= 0.3 and (best is None or o > best[0]):
                    best = (o, ocls, okey)
            if best:
                oc = cand_by_key.get(best[2])
                c["overlap"] = {"cls": best[1], "frac": round(best[0], 2),
                                "other_written": (oc["step"] == 7) if oc else None}
        cb = cellbox.get(c["cell"])
        sp = css.get(c["staff"]) or 16.0
        c["barline_gap_sp"] = (round(min(b[0] - cb[0], cb[2] - b[2]) / sp, 2) if (b and cb and c["kind"] != "bar rest")
                               else None)
        d = want.get(c["cell"], 0.0)
        c["bar_sum"] = "mixed" if d is None else ("short" if d < 0 else ("over" if d > 0 else "adds up"))
    with open(os.path.join(od, "candidates.jsonl"), "w") as fh:
        for c in cands:
            fh.write(json.dumps(c) + "\n")
    # ---- the funnel
    res = {"record": D["src"], "pages": sorted(pages), "rest_ink_same_as_a_box": dup_ink,
           "bar_rest_same_as_a_rest_box": bar_rest_same_as_box}
    kinds = sorted({c["staff_kind"] for c in cands})
    fun = {}
    for sk in ["all"] + kinds:
        cs = [c for c in cands if sk == "all" or c["staff_kind"] == sk]
        row = {"drawn": len(cs)}
        for s in range(2, 8):
            row["after step %d" % s] = sum(1 for c in cs if c["step"] > s) if s < 7 else sum(1 for c in cs if c["step"] == 7)
        row["written plain"] = sum(1 for c in cs if c["outcome"] == "written plain")
        row["written blue"] = sum(1 for c in cs if c["outcome"] == "written blue")
        row["inside a red bar"] = sum(1 for c in cs if c["outcome"] == "inside a red bar")
        row["by kind"] = dict(collections.Counter(c["kind"] for c in cs))
        row["drawn by source"] = dict(collections.Counter(c["source"] for c in cs))
        fun[sk] = row
    res["funnel"] = fun
    res["left_at_step"] = {STEPS[s - 1]: dict(collections.Counter(c["fate"] for c in cands if c["step"] == s).most_common())
                           for s in range(2, 7)}
    rules = collections.Counter(c["fate"] for c in cands if c["step"] < 7)
    notwin = collections.Counter(c["fate"] for c in cands if c["step"] < 7 and not c["twin_written"])
    step_by_fate = {c["fate"]: c["step"] for c in cands}
    res["rules"] = [{"fate": f, "n": n, "step": STEPS[step_by_fate[f] - 1],
                     "words": rule_words(f), "no_written_twin": notwin[f], "by_kind": dict(collections.Counter(c["kind"] for c in cands if c["fate"] == f))}
                    for f, n in rules.most_common()]
    # the three facts: drop rate with / without each
    def rate(cs):
        return (round(sum(1 for c in cs if c["step"] < 7) / len(cs), 3), len(cs)) if cs else (None, 0)
    real_cands = [c for c in cands if c["kind"] != "bar rest"]
    facts = {}
    facts["another box over it"] = {"with": rate([c for c in real_cands if c["overlap"]]),
                                    "without": rate([c for c in real_cands if not c["overlap"]])}
    dropped = [c for c in real_cands if c["step"] < 7]
    facts["dropped: overlapping box kind"] = dict(collections.Counter(
        (c["overlap"]["cls"] if c["overlap"] else "none") for c in dropped).most_common(15))
    facts["dropped: overlapping head/rest box written?"] = dict(collections.Counter(
        str(c["overlap"]["other_written"]) for c in dropped if c["overlap"]))
    near = [c for c in real_cands if c["barline_gap_sp"] is not None]
    facts["within 1 space of a barline"] = {"with": rate([c for c in near if c["barline_gap_sp"] < 1.0]),
                                           "without": rate([c for c in near if c["barline_gap_sp"] >= 1.0])}
    facts["within 0.3 space of a barline (or past it)"] = {"with": rate([c for c in near if c["barline_gap_sp"] < 0.3]),
                                                           "without": rate([c for c in near if c["barline_gap_sp"] >= 0.3])}
    for bs in ("short", "over", "adds up"):
        facts["in a bar that is %s" % bs] = {"with": rate([c for c in real_cands if c["bar_sum"] == bs]),
                                            "without": rate([c for c in real_cands if c["bar_sum"] != bs])}
    facts["dropped with a written box of its own family on the same ink (>=50% of the smaller box)"] = sum(
        1 for c in cands if c["step"] < 7 and c["twin_written"])
    facts["dropped with no written twin"] = sum(1 for c in cands if c["step"] < 7 and not c["twin_written"])
    res["facts"] = facts
    # ---- short by X beside over by X: more often than chance?
    diffs = {}
    for c in cellbox:
        diffs[c] = want.get(c, 0.0) if want.get(c, 0.0) is not None else 99.0
    by_staff = collections.defaultdict(dict)
    for c, d in diffs.items():
        p = c.split("/")
        by_staff["/".join(p[1:4])][int(p[4])] = d

    def pairs(bs):
        n = 0
        for st, cells in bs.items():
            for i, d in cells.items():
                if d < 0 and d != 99.0 and (cells.get(i - 1) == -d or cells.get(i + 1) == -d):
                    n += 1
        return n
    obs = pairs(by_staff)
    rng = random.Random(2564)
    allv = [d for cells in by_staff.values() for d in cells.values()]
    sims = []
    for _ in range(500):
        rng.shuffle(allv)
        it = iter(allv)
        sh = {st: {i: next(it) for i in sorted(cells)} for st, cells in by_staff.items()}
        sims.append(pairs(sh))
    short = sum(1 for d in allv if d < 0)
    over = sum(1 for d in allv if 0 < d < 99.0)
    res["short_beside_over"] = {"bars": len(allv), "short": short, "over": over,
                                "short bars with a neighbour over by the same amount": obs,
                                "chance (500 shuffles of the bar sums across the movement) mean": round(sum(sims) / len(sims), 1),
                                "chance max": max(sims), "p_at_least_observed": sum(1 for s in sims if s >= obs) / len(sims)}
    json.dump(res, open(os.path.join(od, "funnel.json"), "w"), indent=1, default=str)
    print(json.dumps({k: res[k] for k in ("funnel",)}, indent=1))
    print("rules:", [(r["fate"], r["n"]) for r in res["rules"][:25]])
    print(json.dumps(res["facts"], indent=1))
    print(res["short_beside_over"])


if __name__ == "__main__":
    main(sys.argv[1])
