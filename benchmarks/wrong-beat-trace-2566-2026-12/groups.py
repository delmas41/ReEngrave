"""ROADMAP 2.566 -- the slid bars by their FIRST wrong thing (the lane's walk of each bar, truth beside file, with look.py's boxes and the
print), how many of ledger 2.563's 33 'written at another beat' each explains, plain / blue / red, and each group's conditions tested
against the bars whose beats are all right on the same pages.

    python3 groups.py   (reads census.json; writes groups.json)"""
import collections
import json

import bars as BR

# key (plate, page, system, staff, cell) -> (group, first wrong thing, stage that made it so, of the 33, tile box on its own ink or None)
WALK = {
    ("litolff", 2, 0, 0, 1): ("A", "the printed eighth rest that opens the bar is not read (its ink boxed as a double sharp, refused)",
                              "GATHER detector", 2, [634, 436, 660, 466]),
    ("litolff", 2, 0, 1, 1): ("A", "the printed eighth rest that opens the bar is not read (no box drawn)", "GATHER detector", 2, None),
    ("litolff", 2, 0, 1, 5): ("A", "the printed eighth rest that opens the bar is not read (its ink boxed as a double sharp, refused)",
                              "GATHER detector", 1, [1095, 566, 1123, 601]),
    ("litolff", 3, 1, 7, 17): ("A", "the printed quarter rest on beat 2 is not read (boxed as a head, refused too narrow); the clef change "
                               "at the bar's end then written as a half note", "GATHER detector + ADJUDICATE", 0, [2540, 3485, 2562, 3525]),
    ("brahms", 1, 0, 1, 3): ("E", "the first note's flag boxed as a quarter rest and written as one", "GATHER detector, kept by ADJUDICATE",
                             1, [3100, 805, 3121, 885]),
    ("brahms", 1, 0, 3, 3): ("E", "the first chord's flag (lower stem) boxed as a quarter rest and written as one at beat 0",
                             "GATHER detector, kept by ADJUDICATE", 5, [3060, 1472, 3102, 1537]),
    ("brahms", 1, 0, 3, 5): ("E", "the first chord's flag (upper stem) boxed as a quarter rest and written as one; the printed eighth rests "
                             "above refused (stroke into a head, outside its staff)", "GATHER detector, kept by ADJUDICATE", 2,
                             [4377, 1296, 4406, 1383]),
    ("litolff", 2, 1, 9, 11): ("E", "the head's ink boxed also as an eighth rest; both written (the rest in a second line)",
                               "GATHER detector, kept by ADJUDICATE", 0, [2098, 3473, 2128, 3512]),
    ("litolff", 2, 0, 2, 15): ("B", "the resting player's whole-bar rest written INSIDE the playing player's line (as four quarters)",
                               "EXPORT voice placement (one line)", 2, [2398, 728, 2420, 739]),
    ("brahms", 1, 0, 0, 1): ("B", "the lower player's eighth rest, printed under the upper player's note, written next in the same line",
                             "ADJUDICATE voices / EXPORT one line", 3, [2084, 618, 2117, 670]),
    ("brahms", 1, 0, 2, 2): ("B", "the lower player's eighth rest, printed under the upper player's dotted half, written before it in one line",
                             "ADJUDICATE voices / EXPORT one line", 2, [2545, 1129, 2577, 1182]),
    ("brahms", 1, 0, 6, 0): ("B", "the upper player's B4 joined into the lower player's chord (G4+B4); his line one eighth short, padded at its start",
                             "ADJUDICATE voices / EXPORT", 1, [1658, 2102, 1699, 2134]),
    ("brahms", 1, 0, 1, 1): ("D", "the opening chord not written (its value not decided: an eighth and a sixteenth flag box disagree); the "
                             "lower player's rests then strung in one line", "ADJUDICATE duration narrowed -> EXPORT drop", 4,
                             [1979, 789, 2022, 957]),
    ("brahms", 1, 0, 3, 4): ("D", "the second eighth (two heads a step apart) taken by a page-wide claim and not written; the line closes up",
                             "GATHER page claim", 4, [3707, 1328, 3779, 1377]),
    ("litolff", 2, 0, 2, 1): ("D", "the second eighth's lower head boxed twice; one box written a step off, the other dropped; the next "
                              "head slides into its place", "ADJUDICATE / EXPORT", 0, None),
    ("brahms", 1, 0, 5, 0): ("F", "the 9/8 time signature's digit read as a half note and written at beat 0", "GATHER detector, ADJUDICATE "
                             "refused the whole-head box on the meter but not the half-head box", 3, [879, 1762, 918, 1802]),
    ("brahms", 1, 0, 9, 0): ("F", "the trill's two closing grace notes written as a note at the bar's end", "ADJUDICATE (grace not known)", 0, None),
    ("brahms", 1, 0, 10, 0): ("F", "the trill's closing grace notes written as a half note at the bar's end", "ADJUDICATE (grace not known)", 0, None),
    ("litolff", 3, 0, 10, 5): ("F", "a mark on the half note's stem top read as a quarter note after it", "GATHER detector", 0, None),
    ("litolff", 2, 0, 1, 4): ("C", "the chord's stem below the heads read as two more heads, the chord valued a half (bare stem, hollow) though "
                              "the heads are black", "ADJUDICATE duration", 1, None),
    ("litolff", 2, 1, 1, 14): ("C", "the two heads of a second (F5 and G5, side by side) written as two half notes one after the other",
                               "ADJUDICATE chord grouping", 0, None),
}
NOT_SLID = {("litolff", 3, 0, 0, 2): "F6 written Eb6: a wrong pitch at the right beat (the screen's false catch)"}
NAMES = {"A": "a printed rest not read", "E": "a rest read where none is printed (on a flag or a head)",
         "B": "two players written as one line", "D": "a note or chord not written, the line closes up",
         "F": "a mark that is not a note written as a note", "C": "a chord's value or grouping wrong"}


def key(r):
    return (r["plate"], r["page"], r["system"], r["staff"], r["cell"])


def feats(b, prev):
    T = b["truth"]
    f = {}
    f["two players"] = len(T) >= 2
    f["a run of 2+ printed rests"] = any(sum(1 for _ in g) >= 2 for v in T for k, g in __import__("itertools").groupby(v, key=lambda e: e["rest"] and not e["whole"]) if k)
    on = [{e["t"] for e in v if not e["rest"]} for v in T]
    f["a rest over the other player's note"] = len(T) >= 2 and any(e["rest"] and not e["whole"] and any(e["t"] in on[j] for j in range(len(T)) if j != i)
                                                                    for i, v in enumerate(T) for e in v)
    f["a dotted value"] = any(e["dots"] for v in T for e in v)
    f["a tie into the bar"] = bool(prev) and any(e["tie"] for v in prev["truth"] for e in v[-1:])
    f["compound meter (Brahms 6/8, 9/8)"] = b["plate"] == "brahms"
    f["one player has a whole-bar rest (the other plays)"] = len(T) >= 2 and any(e["whole"] for v in T for e in v)
    f["a value written blue"] = any(e.get("flag") == "blue" for v in (b["written"] or []) for e in v)
    f["the bar opens with a printed rest"] = any(v and v[0]["rest"] and not v[0]["whole"] for v in T)
    f["the bar opens with a lone flagged note (eighth or shorter)"] = any(v and not v[0]["rest"] and (v[0]["dur_q"] or 9) <= 0.5 for v in T)
    return f


def shown(b):
    if b["red_marks"]:
        return "red"
    if any(e.get("flag") == "blue" for v in (b["written"] or []) for e in v):
        return "blue"
    return "plain"


def main():
    C = {key(r): r for r in json.load(open("census.json"))}
    B = BR.load()
    byk = {(b["plate"], b["page"], b["system"], b["staff"], b["cell"]): b for b in B}
    slid = [k for k, r in C.items() if r["status"] == "slid" and k not in NOT_SLID]
    assert set(slid) == set(WALK), (set(slid) ^ set(WALK))
    right = [k for k, r in C.items() if r["status"] == "beats_right"]
    out = dict(groups={}, likeness={}, shown={}, plain_slid=[])
    print("SLID BARS (beats wrong): %d, %s" % (len(slid), collections.Counter((k[0], k[1]) for k in slid)))
    for g in "AEBDFC":
        ks = [k for k in slid if WALK[k][0] == g]
        n33 = sum(WALK[k][3] for k in ks)
        pp = collections.Counter("%s p%d" % (k[0][0].upper(), k[1]) for k in ks)
        out["groups"][g] = dict(name=NAMES[g], bars=len(ks), of_33=n33, per_plate=dict(pp),
                                rows=[dict(where="%s p%d %s bar %s" % (k[0], k[1], byk[k]["name"], byk[k]["bar"]), first=WALK[k][1],
                                           stage=WALK[k][2], of_33=WALK[k][3], shown=shown(byk[k])) for k in ks])
        print("\n%s %s: %d bars (%s), %d of the 33" % (g, NAMES[g], len(ks), dict(pp), n33))
        for r in out["groups"][g]["rows"]:
            print("   %-38s [%s] %s | %s | 33:%d" % (r["where"], r["shown"], r["first"][:90], r["stage"], r["of_33"]))
    # likenesses
    def prev_of(k):
        return byk.get((k[0], k[1], k[2], k[3], k[4] - 1))
    F = {k: feats(byk[k], prev_of(k)) for k in slid + right}
    names = list(F[slid[0]].keys())
    print("\nLIKENESS: share of SLID bars (n=%d) against bars with every beat right (n=%d), per group where it is that group's own" % (len(slid), len(right)))
    for nm in names:
        a = sum(F[k][nm] for k in slid)
        c = sum(F[k][nm] for k in right)
        cl = sum(F[k][nm] for k in right if k[0] == "litolff")
        cb = sum(F[k][nm] for k in right if k[0] == "brahms")
        sl = sum(F[k][nm] for k in slid if k[0] == "litolff")
        sb = sum(F[k][nm] for k in slid if k[0] == "brahms")
        nl, nb = sum(1 for k in slid if k[0] == "litolff"), sum(1 for k in slid if k[0] == "brahms")
        rl, rb = sum(1 for k in right if k[0] == "litolff"), sum(1 for k in right if k[0] == "brahms")
        grp = {g: "%d/%d" % (sum(F[k][nm] for k in slid if WALK[k][0] == g), sum(1 for k in slid if WALK[k][0] == g)) for g in "AEBDFC"}
        out["likeness"][nm] = dict(slid=[a, len(slid)], right=[c, len(right)], lit=[sl, nl, cl, rl], bra=[sb, nb, cb, rb], by_group=grp)
        print("  %-58s slid %2d/%d=%3.0f%%  right %3d/%d=%3.0f%% | L %d/%d vs %d/%d | B %d/%d vs %d/%d | %s" % (
            nm, a, len(slid), 100 * a / len(slid), c, len(right), 100 * c / len(right), sl, nl, cl, rl, sb, nb, cb, rb,
            " ".join("%s %s" % kv for kv in grp.items())))
    sh = collections.Counter(shown(byk[k]) for k in slid)
    out["shown"] = dict(sh)
    out["plain_slid"] = ["%s p%d %s bar %s: %s" % (k[0], k[1], byk[k]["name"], byk[k]["bar"], WALK[k][1]) for k in slid if shown(byk[k]) == "plain"]
    out["blue_slid"] = ["%s p%d %s bar %s" % (k[0], k[1], byk[k]["name"], byk[k]["bar"]) for k in slid if shown(byk[k]) == "blue"]
    print("\nSHOWN:", dict(sh))
    for p in out["plain_slid"]:
        print("  PLAIN:", p)
    for p in out["blue_slid"]:
        print("  BLUE :", p)
    json.dump(out, open("groups.json", "w"), indent=1)


if __name__ == "__main__":
    main()
