"""2.378 stage 6 design: who holds the page's ink today, and where readers meet on it (STAGED, read-only).

Reads SAVED files only -- no page run, no gather, no test suite:
  * the bench's default-order settle dumps already on disk
    (`out/claim-order-bench/gap-sweep/<plate>.p<N>/default/<plate>.p<N>.settle.json`, the manager's sweep,
    `env.json` says order_is_default), one per page;
  * the saved one-page slices (`library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>/observations.jsonl`)
    for each page stroke's ink (box w x h x fill) and for the claim rows' units;
  * the bench's own printed timings (`gap-sweep/<plate>.p<N>.txt`, the `[NN s]` per order).

Prints a summary and writes `stage6/count.json`.

Measures (per plate):
  1. Every page stroke's final state in the page settle (decided / merged / contested / refused / unclaimed), counted
     by stroke and by ink.
  2. Who holds the decided ink: each claimant of `claim_order.CLAIM_ORDER`, grouped by HOW it got there: a reader that
     filed a claim at GATHER by named ink, a reader that filed a rectangle, or a detector box chosen only at the settle.
  3. Where two claimants meet on one page stroke (two different claimants among its candidates): the pair, how many
     strokes and how much ink, and who wins under today's order. This is the measured contact graph that any reading
     order has to respect; a pair that never meets cannot be changed by moving one of them.
  4. Claim rows by reader, owner and unit (area / ink / page_ink) on the slices.
  5. The bench's seconds per order replay.
"""
from __future__ import annotations

import collections
import itertools
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.environ.get(
    "STAGE6_BENCH",
    "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/loving-hellman-5d6a6a/out/claim-order-bench/gap-sweep")
SLICES = os.environ.get(
    "STAGE6_SLICES", "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")
OUT = os.path.join(HERE, "stage6", "count.json")

# How each claimant gets ink today (from `claim_order list` + the slices' claim-row units; stage 1).
HOW = {
    "barline": "rectangle filed at GATHER",
    "meter_object": "rectangle filed at GATHER",
    "clef": "rectangle filed at GATHER",
    "column": "rectangle filed at GATHER",
    "key_claim": "rectangle filed at GATHER",
    "key_object": "rectangle filed at GATHER",
    "clef_slot": "rectangle filed at GATHER",
    "word": "rectangle filed at GATHER",
    "bracket": "rectangle filed at GATHER",
    "tremolo": "named ink filed at GATHER, settled as a rectangle",
    "accidental_ink": "named ink filed at GATHER, settled as a rectangle",
    "arc": "named ink filed at GATHER",
    "hairpin": "named ink filed at GATHER",
    "page_heads": "named ink filed at GATHER",
    "page_rests": "named ink filed at GATHER",
    "meter_box": "detector box chosen at the settle",
    "whole_rest": "detector box chosen at the settle",
    "head_ledger": "detector box chosen at the settle",
    "accidental": "detector box chosen at the settle",
    "arc_hairpin_box": "detector box chosen at the settle",
    "dynamic_text_box": "detector box chosen at the settle",
    "mark_dot_box": "detector box chosen at the settle",
    "rest_box": "detector box chosen at the settle",
}


# Which MARK each claimant reads (our grouping, a musician's kinds). Two claimants of one mark meeting on a stroke are
# two readings of the same ink (a witness pair); two of different marks are a real contention the order decides.
# A key accidental the detector boxed as `accidental` is grouped with the key (that is what the ink is, on a header).
MARK = {
    "head_ledger": "notehead", "page_heads": "notehead", "head": "notehead",
    "arc": "slur/tie", "arc_hairpin_box": "slur/tie or hairpin", "hairpin": "hairpin",
    "word": "letters", "dynamic_text_box": "letters", "dynamic": "letters",
    "key_claim": "key", "key_object": "key",
    "clef": "clef", "clef_slot": "clef",
    "meter_box": "time signature", "meter_object": "time signature",
    "rest_box": "rest", "rest": "rest", "whole_rest": "rest", "page_rests": "rest",
    "accidental": "accidental", "accidental_ink": "accidental",
    "barline": "barline", "bracket": "bracket", "column": "header column",
    "tremolo": "tremolo slash", "mark_dot_box": "articulation/dot",
}


def same_mark(a, b):
    ma, mb = MARK.get(a, a), MARK.get(b, b)
    if ma == mb:
        return True
    if "slur/tie or hairpin" in (ma, mb) and {ma, mb} & {"slur/tie", "hairpin"}:
        return True
    if {a, b} <= {"accidental", "key_claim", "key_object"}:
        return True     # the detector's accidental box on a key accidental: the same ink, two names
    return False


def page_dirs():
    out = []
    for name in sorted(os.listdir(BENCH)):
        m = re.fullmatch(r"(brahms|litolff)\.p(\d+)", name)
        if not m:
            continue
        settle = os.path.join(BENCH, name, "default", f"{name}.settle.json")
        env = os.path.join(BENCH, name, "default", f"{name}.env.json")
        if os.path.exists(settle):
            out.append((m.group(1), int(m.group(2)), settle, env, os.path.join(BENCH, f"{name}.txt")))
    return out


def stroke_ink(plate, page):
    """ordinal -> ink px (box w x h x fill) from the slice's page_stroke rows; claim rows by (reader, owner, unit)."""
    ink, units, kinds = {}, collections.Counter(), {}
    path = os.path.join(SLICES, plate, f"p{page}", "observations.jsonl")
    with open(path) as fh:
        for line in fh:
            if '"page_stroke"' not in line and '"claimed_area"' not in line:
                continue
            r = json.loads(line)
            d = r.get("detail") or {}
            if r["quantity"] == "page_stroke":
                b = d.get("stroke_box") or [0, 0, 0, 0]
                ink[int(d["ordinal"])] = float(b[2]) * float(b[3]) * float(d.get("fill") or 0.0)
                kinds[int(d["ordinal"])] = r["value"]
            elif r["quantity"] == "claimed_area":
                owner = r["value"] if isinstance(r["value"], str) else d.get("owner")
                units[(r["reader"], owner, d.get("unit"))] += 1
    return ink, units, kinds


def main():
    pages = page_dirs()
    if not pages:
        print("no saved default settle dumps under", BENCH)
        return 2
    per = collections.defaultdict(lambda: {
        "pages": [], "strokes": 0, "ink": 0.0,
        "state": collections.Counter(), "state_ink": collections.Counter(),
        "owner": collections.Counter(), "owner_ink": collections.Counter(),
        "how_ink": collections.Counter(),
        "pairs": collections.Counter(), "pairs_ink": collections.Counter(), "pair_winner": collections.Counter(),
        "units": collections.Counter(), "seconds": [], "not_default": [],
        "unclaimed_kind": collections.Counter(), "meet_by": collections.Counter(), "meet_by_ink": collections.Counter(),
        "meet": collections.Counter(), "meet_ink": collections.Counter(), "meet_state": collections.Counter()})
    for plate, page, settle_path, env_path, txt_path in pages:
        P = per[plate]
        P["pages"].append(page)
        try:
            env = json.load(open(env_path))
            if not env.get("order_is_default", False):
                P["not_default"].append(page)
        except Exception:
            P["not_default"].append(page)
        ink, units, kinds = stroke_ink(plate, page)
        P["units"].update(units)
        settle = json.load(open(settle_path))
        for k, rec in settle["page_strokes"].items():
            o = int(k)
            w = ink.get(o, 0.0)
            state, fam, owner_keys, _how, _rows, cands = rec
            P["strokes"] += 1
            P["ink"] += w
            P["state"][state] += 1
            P["state_ink"][state] += w
            if state == "unclaimed":
                P["unclaimed_kind"][kinds.get(o, "?")] += w
            claimants = []
            for c in cands:
                cl = c.get("claimant") or c.get("family")
                if cl not in claimants:
                    claimants.append(cl)
            if state in ("decided", "merged"):
                win = None
                for c in cands:
                    if c.get("key") in (owner_keys or []):
                        win = c.get("claimant") or c.get("family")
                        break
                win = win or fam
                P["owner"][win] += 1
                P["owner_ink"][win] += w
                P["how_ink"][HOW.get(win, "other")] += w
            cs = sorted({c for c in claimants if c})
            if len(cs) >= 2:
                marks = {MARK.get(c, c) for c in cs}
                witness_only = all(same_mark(a, b) for a, b in itertools.combinations(cs, 2))
                kind = "one mark, read twice" if witness_only else "two different marks"
                P["meet"][kind] += 1
                P["meet_ink"][kind] += w
                P["meet_state"][(kind, state)] += 1
                if not witness_only:
                    # what kind of claims meet there: every claimant a detector box, a rectangle among them, or only named ink
                    hows = {HOW.get(c, "other") for c in cs}
                    if all(h.startswith("detector box") for h in hows):
                        by = "only detector boxes"
                    elif any(h.startswith("rectangle") for h in hows):
                        by = "a rectangle among them"
                    elif all(h.startswith("named ink") for h in hows):
                        by = "only named ink"
                    else:
                        by = "named ink against a detector box"
                    P["meet_by"][(by, state in ("contested",))] += 1
                    P["meet_by_ink"][by] += w
            for a, b in itertools.combinations(sorted(set(claimants)), 2):
                P["pairs"][(a, b)] += 1
                P["pairs_ink"][(a, b)] += w
                if state in ("decided", "merged"):
                    P["pair_winner"][(a, b, win)] += 1
                else:
                    P["pair_winner"][(a, b, state)] += 1
        if os.path.exists(txt_path):
            for m in re.finditer(r"\[(\d+) s\]", open(txt_path).read()):
                P["seconds"].append(int(m.group(1)))

    out = {}
    for plate, P in sorted(per.items()):
        tot, ink = P["strokes"], P["ink"] or 1.0
        print(f"\n== {plate}: {len(P['pages'])} pages {sorted(P['pages'])}  page strokes {tot}  ink {P['ink']:.0f} px"
              + (f"  NOT DEFAULT: {P['not_default']}" if P["not_default"] else ""))
        print("  state (strokes / share of ink):")
        for s, n in P["state"].most_common():
            print(f"    {s:10s} {n:6d}  {P['state_ink'][s] / ink:6.1%}")
        print("  unclaimed ink by the stroke's shape (share of ALL ink):")
        for k, v in P["unclaimed_kind"].most_common():
            print(f"    {v / ink:6.1%}  {k}")
        print("  decided ink, by how its holder got it:")
        for h, v in P["how_ink"].most_common():
            print(f"    {v / ink:6.1%}  {h}")
        print("  decided ink by claimant:")
        for cl, v in P["owner_ink"].most_common():
            print(f"    {v / ink:6.1%}  {P['owner'][cl]:6d} strokes  {cl}")
        print("  page strokes where two or more claimants meet:")
        for kind, n in P["meet"].most_common():
            st = {k[1]: v for k, v in P["meet_state"].items() if k[0] == kind}
            print(f"    {kind}: {n} strokes, {P['meet_ink'][kind] / ink:.1%} of ink; " +
                  ", ".join(f"{s} {v}" for s, v in sorted(st.items(), key=lambda kv: -kv[1])))
        print("  where DIFFERENT marks meet, what kind of claims meet (strokes, of them contested, share of ink):")
        for by in sorted({k[0] for k in P["meet_by"]}):
            n = P["meet_by"][(by, False)] + P["meet_by"][(by, True)]
            print(f"    {by}: {n} strokes, contested {P['meet_by'][(by, True)]}, {P['meet_by_ink'][by] / ink:.1%} of ink")
        print("  claimants meeting on one page stroke (pair: strokes, share of ink; who holds it today):")
        for (a, b), n in P["pairs"].most_common(25):
            wins = {k[2]: v for k, v in P["pair_winner"].items() if k[0] == a and k[1] == b}
            wtxt = ", ".join(f"{k} {v}" for k, v in sorted(wins.items(), key=lambda kv: -kv[1]))
            print(f"    {a} x {b}: {n} ({P['pairs_ink'][(a, b)] / ink:.2%}); {wtxt}")
        print("  of those, DIFFERENT marks meeting (top 20):")
        diff = [(ab, n) for ab, n in P["pairs"].most_common() if not same_mark(*ab)][:20]
        for (a, b), n in diff:
            wins = {k[2]: v for k, v in P["pair_winner"].items() if k[0] == a and k[1] == b}
            wtxt = ", ".join(f"{k} {v}" for k, v in sorted(wins.items(), key=lambda kv: -kv[1])[:5])
            print(f"    {a} x {b}: {n} ({P['pairs_ink'][(a, b)] / ink:.2%}); {wtxt}")
        secs = P["seconds"]
        if secs:
            secs_sorted = sorted(secs)
            print(f"  bench seconds per order replay: n={len(secs)} min {secs_sorted[0]} median {secs_sorted[len(secs) // 2]} max {secs_sorted[-1]}")
        print("  claim rows on the slices (reader, owner, unit):")
        for k, n in P["units"].most_common(30):
            print(f"    {n:6d}  {k}")
        out[plate] = {
            "pages": sorted(P["pages"]), "strokes": tot, "ink_px": round(P["ink"]),
            "state": dict(P["state"]), "state_ink_share": {k: round(v / ink, 4) for k, v in P["state_ink"].items()},
            "unclaimed_kind_ink_share": {k: round(v / ink, 4) for k, v in P["unclaimed_kind"].items()},
            "how_ink_share": {k: round(v / ink, 4) for k, v in P["how_ink"].items()},
            "owner_strokes": dict(P["owner"]), "owner_ink_share": {k: round(v / ink, 4) for k, v in P["owner_ink"].items()},
            "pairs": [{"a": a, "b": b, "strokes": n, "ink_share": round(P["pairs_ink"][(a, b)] / ink, 5),
                       "held_by": {k[2]: v for k, v in P["pair_winner"].items() if k[0] == a and k[1] == b}}
                      for (a, b), n in P["pairs"].most_common()],
            "claim_rows": [{"reader": k[0], "owner": k[1], "unit": k[2], "rows": n} for k, n in P["units"].most_common()],
            "bench_seconds": sorted(secs), "not_default": P["not_default"],
            "meet": {k: {"strokes": n, "ink_share": round(P["meet_ink"][k] / ink, 4),
                         "state": {s[1]: v for s, v in P["meet_state"].items() if s[0] == k}}
                     for k, n in P["meet"].items()},
            "different_marks_by_claim_kind": {by: {"strokes": P["meet_by"][(by, False)] + P["meet_by"][(by, True)],
                                                   "contested": P["meet_by"][(by, True)],
                                                   "ink_share": round(P["meet_by_ink"][by] / ink, 4)}
                                              for by in {k[0] for k in P["meet_by"]}},
            "pairs_different_marks": [{"a": a, "b": b, "strokes": n, "ink_share": round(P["pairs_ink"][(a, b)] / ink, 5),
                                       "held_by": {k[2]: v for k, v in P["pair_winner"].items() if k[0] == a and k[1] == b}}
                                      for (a, b), n in P["pairs"].most_common() if not same_mark(a, b)],
        }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
