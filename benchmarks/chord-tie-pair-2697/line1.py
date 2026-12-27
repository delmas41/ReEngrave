"""lane 2.697, [6.8] line 1 -- ONE ink situation counted both ways, by the reader's own rule, the ink claims from `claim_readout ink` (ink_page.py):
THE SITUATION: two curves between two neighbouring two-note chords, one over the top notes and one under the bottom notes -- every pair of curves
rule TWO's own reader (`chord_tie_pair.pair_reading`, asked by the page binding) finds standing so. For each: what his bar truth says of the chord's
two ties, whether the saved read (switch unset) had them right, and whether the ink of BOTH curves is claimed once as an arc on the page ledger.
usage: line1.py TAG...      (TAG = read.pN, e.g. f013.p3; needs runs_final/TAG.{unset,both}.json, runs/TAG.both.pairs.json, ink/TAG.json)"""
import sys, json, collections, pathlib
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71"
sys.path.insert(0, ROOT)
from tools.omr.staged import chord_tie_pair as C
S = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697")
STANDS = (None, "a_note_moves_or_the_curve_tilts", "a_curve_is_read_a_slur", "a_written_tie_joins_other_notes", "the_binder_could_not_read_the_accidental",
          "second_note_prints_its_own_sign", "both_already_ties")
tot = collections.Counter(); rows = []
for tag in sys.argv[1:]:
    U = json.load(open(S / "runs_final" / (tag + ".unset.json"))); B = json.load(open(S / "runs_final" / (tag + ".both.json")))
    P = json.load(open(S / "runs_final" / (tag + ".both.pairs.json"))); INK = json.load(open(S / "ink" / (tag + ".json")))["curves"]
    key = lambda i: (i["page"], i["system"], i["staff"], i["cell"])
    ties_u = collections.defaultdict(list); ties_b = collections.defaultdict(list)
    for X, d in ((U, ties_u), (B, ties_b)):
        for i in X["items"]:
            if i["kind"] == "tie": d[key(i)].append(i)
    seen = set()
    for p in P:
        if p["rule"] != "two" or p["result"].get("why") not in STANDS: continue
        k2 = (p["cap"]["row"], p["cup"]["row"])
        c = dict(look=12.0, margin=0.5, share=0.25, same_level=0.1); c.update(p.get("consts") or {})
        col, _w = C.end_column(p["cap"]["ends"][0], p["heads"], p["sp"], c["look"], c["margin"], c["share"], c["same_level"])
        if col is None: continue
        cell = tuple(int(x) for x in col[0]["keys"][0].split("/")[1:5])
        if (cell, ) in seen or k2 in seen: continue
        seen.add(k2); seen.add((cell,))
        tu, tb = ties_u.get(cell, []), ties_b.get(cell, [])
        both_tied = len(tu) >= 2 and all(i.get("truth") == "tied" for i in tu)
        state = "not both tied in his truth" if not both_tied else ("right" if all(i["verdict"] == "right" for i in tu) else "lost")
        def claimed(c):
            # matched BY PLACE (the two reads number their rows differently): the traced curve whose box holds both of this curve's ink ends
            (ax, ay), (bx, by) = c["ends"]; best = None
            for v in INK.values():
                bb = v.get("bbox")
                if not bb or not v.get("n"): continue
                if bb[0] - 8 <= ax <= bb[2] + 8 and bb[0] - 8 <= bx <= bb[2] + 8 and bb[1] - 8 <= ay <= bb[3] + 8 and bb[1] - 8 <= by <= bb[3] + 8:
                    a = (bb[2] - bb[0]) * (bb[3] - bb[1])
                    if best is None or a < best[0]: best = (a, v)
            return None if best is None else best[1].get("arc_once", 0) / best[1]["n"]
        ca, cu = claimed(p["cap"]), claimed(p["cup"])
        once = ca is not None and cu is not None and ca >= 0.8 and cu >= 0.8
        now = "" if state != "lost" else ("READ" if all(i["verdict"] == "right" for i in tb) else "part" if sum(i["verdict"] == "right" for i in tb) > sum(i["verdict"] == "right" for i in tu) else "still lost")
        tot[(tag.split(".")[0][:2], state, "both curves claimed once as an arc" if once else "not both claimed once")] += 1
        if now: tot[(tag.split(".")[0][:2], "lost ->", now)] += 1
        rows.append((tag, (tu[0]["where"] if tu else str(cell)), state, now, p["result"].get("why") or "OK", None if ca is None else round(ca, 2), None if cu is None else round(cu, 2)))
for r in rows: print("  ", *r)
for k, v in sorted(tot.items()): print(v, *k)
