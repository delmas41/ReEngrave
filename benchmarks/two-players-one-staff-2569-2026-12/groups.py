"""ROADMAP 2.569 step 3 -- the two-player wind bars of Sean's three pages grouped by what the PAGE shows (from his truth), each bar's damage
(a mark at a wrong beat, wrong length, wrong pitch or not written; a chord holding both players at their right beat and length is LAYOUT only),
and the stage facts each group shares, tested against the bars of the same group written RIGHT.

    python3 groups.py        (reads SC/2569/trace_rows.json from trace.py)"""
import collections
import json

SC = "/private/tmp/claude-501/s/939606582134/scratchpad/2569/"


def dkind(r):
    """'line' (beat, length, other line, a chord with the other player at a wrong length, or a kept mark not written), 'pitch', 'gather'
    (no box, or its box refused at GATHER / given to another staff), or None (right, shared rest, layout-only chord)."""
    if not damage(r):
        return None
    f = r.get("first") or ""
    if f.startswith("GATHER") or (r["verdict"] == "not written" and r["glyph"] is None and not f.startswith("EXPORT")):
        return "gather"
    if r["verdict"] == "wrong pitch":
        return "pitch"
    return "line"


def damage(r):
    if r["verdict"] in ("right", "rest shared"):
        return False
    if r["verdict"] == "folded" and r["wq"] is not None and abs((r["wq"] or 0) - (r["q"] or 0)) < 1e-6:
        return False
    return True


def group_of(rs):
    if rs[0]["pop"] == "TOGETHER":
        return "G4 both players on one stem, same rhythm (chords)"
    v = {1: [], 2: []}
    for r in rs:
        v[r["player"]].append((r["t"], r["q"], r["what"]))
    rh = {k: sorted({(t, q, w == "rest") for t, q, w in x}) for k, x in v.items()}
    if any(w == "rest" and q is None for t, q, w in v[1] + v[2]):
        return "G1a one player rests the whole bar, the other plays"
    if sorted(v[1]) == sorted(v[2]):
        return "G3 unison, both players on one pitch (a 2)"
    if rh[1] == rh[2]:
        return "G2 two lines, same rhythm, own stems"
    return "G1b two lines in different rhythms inside the bar (one moves while the other holds or rests)"


def main():
    D = json.load(open(SC + "trace_rows.json"))
    rows = D["rows"]
    bars = collections.defaultdict(list)
    for r in rows:
        bars[(r["plate"], r["page"], r["system"], r["staff"], r["cell"])].append(r)
    out = []
    for k, rs in sorted(bars.items()):
        g = group_of(rs)
        dm = [r for r in rs if damage(r)]
        lay = [r for r in rs if r["verdict"] == "folded" and not damage(r)]
        gather = [r for r in dm if dkind(r) == "gather"]
        line = [r for r in dm if dkind(r) == "line"]
        pitch = [r for r in dm if dkind(r) == "pitch"]
        exp = rs[0]["bar_export"]
        one_line = "(one line)" in exp
        fused = "2.90 fused" in exp or "untagged" in exp
        out.append(dict(key=k, name=rs[0]["name"], bar=rs[0]["bar"], group=g, n=len(rs), damage=len(dm), layout=len(lay), gather=len(gather),
                        p2_damage=sum(1 for r in dm if r["player"] == 2), line=len(line), line_p2=sum(1 for r in line if r["player"] == 2), pitch=len(pitch), one_line=one_line, fused=fused, rec=rs[0]["bar_rec"], export=exp,
                        same_stem=rs[0]["bar_same_stem"] > 0, updown=any(r["dir"] == "up" for r in rs) and any(r["dir"] == "down" for r in rs),
                        undecided_dir=any(r["what"] != "rest" and r["glyph"] and r["glyph_src"] == "written" and r["dir"] is None for r in rs),
                        rec_apart=("players apart" in rs[0]["bar_rec"]), rest_lost=any(r["what"] == "rest" and r["verdict"] == "not written" and (r.get("first") or "").startswith("GATHER") for r in rs)))
    json.dump(out, open(SC + "groups.json", "w"), default=str)
    G = collections.defaultdict(list)
    for b in out:
        G[b["group"]].append(b)
    for g in sorted(G):
        bs = G[g]
        dmg = [b for b in bs if b["line"] > 0]
        ok = [b for b in bs if b["line"] == 0]
        print("\n%s: bars %d, marks %d | LINE damage: bars %d, marks %d (player 2: %d) | pitch %d | GATHER %d | layout-only chord %d"
              % (g, len(bs), sum(b["n"] for b in bs), len(dmg), sum(b["line"] for b in bs), sum(b["line_p2"] for b in bs),
                 sum(b["pitch"] for b in bs), sum(b["gather"] for b in bs), sum(b["layout"] for b in bs)))
        for f in ("one_line", "fused", "same_stem", "updown", "undecided_dir", "rest_lost", "rec_apart"):
            a = sum(1 for b in dmg if b[f])
            c = sum(1 for b in ok if b[f])
            print("   %-14s damaged %2d/%2d   right %2d/%2d" % (f, a, len(dmg), c, len(ok)))
        for b in bs:
            print("     %s %-9s %-4s line %2d pitch %d gather %d layout %2d | %s | %s" % (b["key"][0][:3], b["name"], b["bar"], b["line"], b["pitch"], b["gather"],
                                                                          b["layout"], b["rec"].replace("record: ", ""), b["export"][:110]))


if __name__ == "__main__":
    main()
