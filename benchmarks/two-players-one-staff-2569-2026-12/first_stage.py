"""ROADMAP 2.569 step 2 -- per mark of a two-player wind bar NOT written right: the first stage where its player stops being its own line,
named from the trace (trace.py rows) and the bar groups (groups.py). Prints the counts per player."""
import collections
import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import groups as GR  # noqa: E402

SC = "/private/tmp/claude-501/s/939606582134/scratchpad/2569/"


def label(r, b, lone):
    k = GR.dkind(r)
    if r["verdict"] == "rest shared":
        return "not lost: a rest both players share, written once"
    if r["verdict"] == "folded" and k is None:
        return "not lost: both players right, written as one chord (layout only)"
    if k is None:
        return None
    if k == "gather":
        return "GATHER: no box, or its box refused / given away (" + (r.get("first") or "").split(": ", 1)[-1][:40] + ")"
    if k == "pitch":
        return "ADJUDICATE: pitch read wrong (not a two-player cause)"
    rec = b["rec"]
    exp = b["export"]
    if "players apart" in rec:
        return "EXPORT: the record had the two players apart; the export wrote " + ("one line" if b["one_line"] else "two lines, a mark misplaced")
    if lone:
        return "ADJUDICATE: the players never sound at one beat with opposite stems, Q.VOICES " + rec.replace("record: ", "").split(" (")[0] + \
               "; then EXPORT wrote " + ("one line" if b["one_line"] else "two lines, a mark misplaced")
    return "EXPORT: same-rhythm lines; " + ("one line" if b["one_line"] else "two lines") + " (" + \
        ("a rest of the bar lost or extra" if b["rest_lost"] or "unequal" in exp else "other") + ")"


def main():
    D = json.load(open(SC + "trace_rows.json"))
    G = {tuple(b["key"]): b for b in json.load(open(SC + "groups.json"))}
    bars = collections.defaultdict(list)
    for r in D["rows"]:
        bars[(r["plate"], r["page"], r["system"], r["staff"], r["cell"])].append(r)
    c = collections.Counter()
    out = []
    for k, rs in bars.items():
        b = G[k]
        on = {1: set(), 2: set()}
        for r in rs:
            if r["what"] != "rest":
                on[r["player"]].add(r["t"])
        lone = bool(on[1]) and bool(on[2]) and on[1] != on[2]
        for r in rs:
            lb = label(r, b, lone)
            if lb:
                c[(r["player"], lb)] += 1
                r["first2"] = lb
                r["group"] = b["group"]
                out.append(r)
    json.dump(out, open(SC + "first_stage.json", "w"), default=str)
    for p in (2, 1):
        print("PLAYER %d" % p)
        for (pp, lb), n in sorted(c.items(), key=lambda x: -x[1]):
            if pp == p:
                print("  %3d  %s" % (n, lb))


if __name__ == "__main__":
    main()
