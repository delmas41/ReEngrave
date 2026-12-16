"""ROADMAP 2.569 -- Sean's bar truth on Litolff p2, p3 and Brahms p1 scored PER PLAYER against the written file (read-only; the written files
lane 2.563 exported, walked by lane 2.566's `bars.py`).

HOW A TWO-PLAYER BAR IS TOLD FROM HIS TRUTH: his bar text separates voices with `||`. Where both players of a wind staff move together he
writes one voice of chords (`C6+Eb6/4`); he writes two voices exactly where the two lines differ -- different lengths sounding together, one
player resting while the other plays, or a unison printed with two stems (`F5/2 || F5/2`). So:
    TWO      -- his bar has two voices (the population of this lane)
    TOGETHER -- one voice holding a chord on a wind / brass staff (both players, same rhythm)
    ONE      -- one voice and no chord
Strings with `||` (divisi, Cello & Bass) are kept apart from winds in every count.

PER MARK (each note pitch and each rest of each player): his voice is paired with the written voice that holds most of its (beat, pitch);
then, one written mark to one truth mark, the mark is
    right            same beat, same pitch (rest: same beat), same length, in the paired written voice, not in a chord with the other player
    folded           right beat and pitch but written in ONE chord with the other player's note (their lines fused into one)
    other line       right beat and pitch but in the other written voice
    wrong length     right beat and pitch, paired voice, length differs
    wrong beat       its pitch is written in the bar at another beat (one not claimed by a truth mark at that beat)
    wrong pitch      a different pitch written at its beat in its voice, unclaimed
    not written      nothing; a rest whose time the voice only holds silent (`<forward>`) counts here and is flagged `held_silent`

    import players; R = players.score()      # list of mark rows, list of bar rows
Nothing here changes the pipeline."""
import collections
import itertools
import re
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wrong-beat-trace-2566-2026-12"))
import bars as BW  # noqa: E402

WIND = ("flute", "oboe", "clarinet", "bassoon", "horn", "trumpet", "contrabassoon", "trombone")


def kind_of(name):
    n = (name or "").lower()
    if "timp" in n:
        return "timpani"
    if any(w in n for w in WIND):
        return "wind"
    return "strings"


def pop_of(b):
    if len(b["truth"]) >= 2:
        return "TWO"
    if any(len(e["pitches"]) > 1 for v in b["truth"] for e in v):
        return "TOGETHER"
    return "ONE"


def _eq(a, b):
    return a is not None and b is not None and abs(a - b) < 1e-6


def _wmarks(written):
    """flat written marks: (wv, idx_event, t, pitch|None, dur, event)"""
    out = []
    for wv, v in enumerate(written or []):
        for ei, e in enumerate(v):
            if e.get("hidden"):
                out.append(dict(wv=wv, ei=ei, t=e["t"], p="HOLD", q=e["dur_q"], ev=e))
            elif e["rest"]:
                out.append(dict(wv=wv, ei=ei, t=e["t"], p=None, q=e["dur_q"], whole=e["whole"], ev=e, rg=(e["rg"][0] if e.get("rg") else None)))
            else:
                for k, p in enumerate(e["pitches"]):
                    out.append(dict(wv=wv, ei=ei, t=e["t"], p=p, q=e["dur_q"], ev=e, rg=(e["rg"][k] if k < len(e["rg"]) else None),
                                    chord=len(e["pitches"]), mates=[x for x in e["pitches"] if x != p] if len(e["pitches"]) > 1 else []))
    return out


def _tmarks(truth):
    out = []
    for tv, v in enumerate(truth):
        for ei, e in enumerate(v):
            if e.get("hidden"):
                continue
            if e["rest"]:
                out.append(dict(tv=tv, t=e["t"], p=None, q=e["dur_q"], whole=e["whole"]))
            else:
                for p in e["pitches"]:
                    out.append(dict(tv=tv, t=e["t"], p=p, q=e["dur_q"], tie=e["tie"], mates=[x for x in e["pitches"] if x != p]))
    return out


def pair_voices(tm, wm, ntv, nwv):
    """truth voice -> written voice, the assignment holding most (beat, pitch) agreements; with one written voice every truth voice maps to it."""
    if nwv == 0:
        return {v: None for v in range(ntv)}
    score = collections.Counter()
    for a in tm:
        for w in wm:
            if w["p"] != "HOLD" and _eq(a["t"], w["t"]) and a["p"] == w["p"]:
                score[(a["tv"], w["wv"])] += 1
    best, bs = None, -1
    wvs = list(range(nwv))
    for perm in itertools.product(wvs, repeat=ntv):
        if ntv <= nwv and len(set(perm)) < ntv:
            continue
        s = sum(score[(i, perm[i])] for i in range(ntv))
        if s > bs:
            best, bs = perm, s
    return {i: best[i] for i in range(ntv)}


def _split_together(truth):
    """a TOGETHER wind bar (one voice of chords) as Sean's 2026-12-14 convention reads it: the upper note of each chord the first player, the
    lower the second; a single note or a rest is both players' (2026-11-19, unison)."""
    v1, v2 = [], []
    for e in truth[0]:
        if e["rest"] or len(e["pitches"]) < 2:
            v1.append(dict(e))
            v2.append(dict(e))
            continue
        ps = sorted(e["pitches"], key=_height)
        v1.append(dict(e, pitches=[ps[-1]]))
        v2.append(dict(e, pitches=ps[:-1]))
    return [v1, v2]


def _height(p):
    m = re.fullmatch(r"([A-G])(bb|b|#|x|n)?(-?\d+)", p)
    return int(m.group(3)) * 7 + "CDEFGAB".index(m.group(1))


def score_bar(b):
    pop0 = pop_of(b)
    if pop0 == "TOGETHER" and kind_of(b["name"]) == "wind":
        b = dict(b, truth=_split_together(b["truth"]))
    tm = _tmarks(b["truth"])
    wm = _wmarks(b["written"])
    nwv = len(b["written"] or [])
    vmap = pair_voices(tm, wm, len(b["truth"]), nwv)
    used = set()
    rows = []
    other_at = collections.defaultdict(set)      # (tv, t) -> pitches the OTHER truth voice sounds at t
    for a in tm:
        if a["p"]:
            for c in tm:
                if c["tv"] != a["tv"] and c["p"] and _eq(c["t"], a["t"]):
                    other_at[(a["tv"], a["t"])].add(c["p"])
    # order: player 1 first, so a unison printed as ONE head goes to player 1 and the second player's note is 'folded'
    order = sorted(range(len(tm)), key=lambda i: (tm[i]["tv"], tm[i]["t"]))
    res = {}

    def take(i, pred):
        for j, w in enumerate(wm):
            if j in used:
                continue
            if pred(w):
                used.add(j)
                return w
        return None

    for i in order:      # pass 1: exact beat and pitch (or rest at beat), paired voice first
        a = tm[i]
        mv = vmap.get(a["tv"])
        same = (lambda w: w["p"] == a["p"] and w["p"] != "HOLD" and _eq(w["t"], a["t"]))
        w = take(i, lambda w: same(w) and w["wv"] == mv) or take(i, same)
        if w is None and a["p"]:
            # a unison printed as one head: the other player's note at this beat with this pitch is ALREADY taken by player 1
            if a["p"] in other_at[(a["tv"], a["t"])]:
                for j, w2 in enumerate(wm):
                    if j in used and w2["p"] == a["p"] and _eq(w2["t"], a["t"]):
                        res[i] = ("folded", w2, "unison_one_head")
                        break
            if i in res:
                continue
        if w is None:
            continue
        if a["p"] is None:
            lenok = (a["whole"] and w.get("whole")) or _eq(a["q"], w["q"]) or (a["whole"] and _eq(w["q"], w["q"]) and w.get("whole"))
            if w["wv"] != mv:
                res[i] = ("other line", w, None)
            else:
                res[i] = ("right" if lenok else "wrong length", w, None)
            continue
        fold = [m for m in w.get("mates", []) if m in other_at[(a["tv"], a["t"])]]
        if fold:
            res[i] = ("folded", w, "chord_with_the_other")
        elif w["wv"] != mv:
            res[i] = ("other line", w, None)
        elif _eq(a["q"], w["q"]):
            res[i] = ("right", w, None)
        else:
            res[i] = ("wrong length", w, None)
    for i in order:      # pass 2: what is left
        if i in res:
            continue
        a = tm[i]
        mv = vmap.get(a["tv"])
        if a["p"]:
            w = take(i, lambda w: w["p"] == a["p"])
            if w is not None:
                res[i] = ("wrong beat", w, None)
                continue
            w = take(i, lambda w: w["p"] not in (None, "HOLD") and _eq(w["t"], a["t"]) and (w["wv"] == mv or mv is None))
            if w is not None:
                res[i] = ("wrong pitch", w, None)
                continue
            res[i] = ("not written", None, None)
        else:
            w = take(i, lambda w: w["p"] is None)
            if w is not None and (w["wv"] == mv):
                res[i] = ("wrong beat", w, None)
                continue
            if w is not None:
                res[i] = ("other line", w, "rest_at_another_beat")
                continue
            hold = [w for w in wm if w["p"] == "HOLD" and w["wv"] == mv and w["t"] <= a["t"] + 1e-6 < w["t"] + (w["q"] or 0)]
            mate = [j for j in res if tm[j]["tv"] != a["tv"] and tm[j]["p"] is None and _eq(tm[j]["t"], a["t"])
                    and (_eq(tm[j]["q"], a["q"]) or (tm[j].get("whole") and a.get("whole"))) and res[j][0] == "right"]
            if mate:
                res[i] = ("rest shared", res[mate[0]][1], "held_silent" if hold else "one_voice")
                continue
            res[i] = ("not written", None, "held_silent" if hold else None)
    extra = [w for j, w in enumerate(wm) if j not in used and w["p"] != "HOLD"]
    for i in range(len(tm)):
        v, w, why = res[i]
        a = tm[i]
        rows.append(dict(plate=b["plate"], page=b["page"], system=b["system"], staff=b["staff"], cell=b["cell"], bar=b["bar"], name=b["name"],
                         kind=kind_of(b["name"]), pop=pop0, player=a["tv"] + 1, t=a["t"], what=(a["p"] or "rest"), q=a["q"],
                         whole=a.get("whole", False), verdict=v, why=why, wv=(w["wv"] + 1 if w else None), wt=(w["t"] if w else None),
                         wq=(w["q"] if w else None), wp=(w["p"] if w else None), rg=(w.get("rg") if w else None),
                         wchord=(w.get("chord") if w else None), mapped=(vmap.get(a["tv"]) + 1 if vmap.get(a["tv"]) is not None else None)))
    return rows, extra, vmap


def score():
    B = BW.load()
    rows, brs = [], []
    for b in B:
        r, extra, vmap = score_bar(b)
        rows.extend(r)
        brs.append(dict(plate=b["plate"], page=b["page"], system=b["system"], staff=b["staff"], cell=b["cell"], bar=b["bar"], name=b["name"],
                        kind=kind_of(b["name"]), pop=pop_of(b), n_truth_voices=len(b["truth"]), n_written_voices=len(b["written"] or []),
                        extra=len(extra), red=len(b["red_marks"]), blue=bool(b["blue_marks"]) or any(
                            e.get("flag") == "blue" or "blue" in (e.get("flags") or []) for v in (b["written"] or []) for e in v),
                        truth_text=b["truth_text"], marks=len(r), right=sum(1 for x in r if x["verdict"] == "right"),
                        written_text=(" || ".join(" ".join(BW.fmt_ev(e) for e in v) for v in b["written"]) if b["written"] else "NONE"),
                        box=b["box"]))
    return rows, brs


if __name__ == "__main__":
    rows, brs = score()
    VER = ("right", "rest shared", "folded", "other line", "wrong length", "wrong beat", "wrong pitch", "not written")
    print("per-mark verdicts by population, staff kind and player (truth marks: every pitch and every rest)")
    c = collections.Counter((r["pop"], r["kind"], r["player"], r["verdict"]) for r in rows)
    keys = sorted({(r["pop"], r["kind"], r["player"]) for r in rows})
    for k in keys:
        n = sum(c[k + (v,)] for v in VER)
        print("  %-8s %-8s player %d  n=%4d  " % (k + (n,)) + "  ".join("%s %d" % (v, c[k + (v,)]) for v in VER if c[k + (v,)]))
