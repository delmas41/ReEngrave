"""ROADMAP 2.719 -- WHICH NOTE A STACCATO, AN ACCENT OR A TRILL BELONGS TO (pure geometry; `note_mark_ink` measures, `adjudicators/note_mark_binding` decides).

Sean (2026-12-22): "Stacato and accents need to be attached to a specific note. It doesn't matter what pitch they are or how many heads are on the
stem." An accent is only ever for one note, above or below. THE RULE, in our words (not confirmed by Sean): a staccato belongs to the note it stands
just over or under -- its heads first, the end of its stem next, beside the stem last; of two notes the nearer. Of two dots on one
note, the one with another note about as near goes to that one. A wedge's point looks at its note. An
accent goes to one note and a note takes one accent, shared out over the whole page so that the nearest pairs win. Where an accent stands about as near the note
over it as the note under it, look at the other accents of its printed COLUMN: on notes stemmed the way the upper note is, do they stand under their notes? on notes
stemmed the way the lower one is, over theirs? It is for the note whose like is accented so. Where that tells nothing, the nearer note. Always DOUBTFUL (blue). A trill belongs to the nearest note
under it. NEVER a note no reader kept; NEVER two marks of one kind on one note; NEVER one accent on two notes.
His places (Sean, 2026-12-29): Brahms p5 bar 89 "No wait. It is violin 2", bars 84 and 85 "Trumpets"; and p4 bar 60, his cello. They go to the upper staff and to
the lower one, so NEVER by "the upper staff" or "the staff below".
Every distance is from ink to ink, in staff spaces.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

#: how far from its note a staccato may stand, in spaces: over the heads, past the end of the stem, beside the stem
REACH = dict(head=1.6, tip=.95, stem=1.6)
#: what a place costs beside the plain one over the heads
PENALTY = dict(head=0.0, tip=.5, stem=.3)
#: an accent stands no farther from its note than this, and no farther to its side
ACCENT_REACH, ACCENT_SIDE = 4.5, .95
#: leaving an accent on no note costs this much (so it is bound wherever a note is in reach)
ACCENT_ALONE = 5.0
#: a note over an accent and a note under it, this nearly as far (spaces): the distance alone does not tell (it is right at Brahms p5 bar 89, by .13, and wrong at
#: p4 bar 60, by .14)
ACCENT_TIE = .2
#: accents of one printed column stand within this of each other, side to side (spaces)
COLUMN_WIDTH = 1.1
TRILL_REACH, TRILL_SIDE = 7.0, 1.6
#: of two dots on one note, one may go to its other note where that is no more than this much farther (spaces)
SHARE_COST = .5


def area_shared(a: Sequence[float], b: Sequence[float]) -> float:
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def overlap(a: Sequence[float], b: Sequence[float]) -> float:
    """Shared area over the smaller one's area."""
    s = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
    return area_shared(a, b) / max(1.0, s)


def column(heads: Sequence[Dict[str, Any]], stems: Dict[str, Any]) -> Dict[str, Any]:
    """One note or chord: its heads (`{box, members}`) and its stems, with the outline the rule measures from."""
    bs = [tuple(h["box"]) for h in heads]
    xs = sorted((b[0] + b[2]) / 2 for b in bs)
    n = len(xs)

    def mid(b: Sequence[float]) -> float:
        return (b[0] + b[2]) / 2
    return dict(heads=[dict(box=list(h["box"]), members=list(h["members"]), how=h.get("how", "ink")) for h in heads], bs=bs,
                x0=min(b[0] for b in bs), x1=max(b[2] for b in bs), T=min(b[1] for b in bs), B=max(b[3] for b in bs),
                X=(xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2), Xs=[mid(b) for b in bs],
                Xt=mid(min(bs, key=lambda b: b[1])), Xb=mid(max(bs, key=lambda b: b[3])), up=stems.get("up"), dn=stems.get("dn"))


def staff_of(e: Dict[str, Any]) -> Optional[Tuple[str, ...]]:
    """The staff most of the note's heads were read on (`glyph/page/system/staff/...`), or None where the keys name none."""
    n: Dict[Tuple[str, ...], int] = {}
    for h in e["heads"]:
        for m in h["members"]:
            k = tuple(str(m).split("/")[1:4])
            if len(k) == 3:
                n[k] = n.get(k, 0) + 1
    return max(n, key=lambda k: (n[k], k)) if n else None


def place(q: Dict[str, Any], e: Dict[str, Any], sp: float, side: float = .45) -> Optional[Tuple[str, float, bool, float]]:
    """Does the mark stand over or under this note? (where: over the heads, past the stem's end or beside the stem; the gap; over it?; how far to its side)"""
    out = []
    for up in (True, False):
        edge, st, hx = (e["T"], e["up"], e["Xt"]) if up else (e["B"], e["dn"], e["Xb"])
        lo = hi = hx
        if len(e["bs"]) > 1 and max(e["Xs"]) - min(e["Xs"]) > .6 * sp:
            lo, hi = min(e["Xs"]), max(e["Xs"])
        if (q["cy"] > edge) if up else (q["cy"] < edge):
            continue
        g = ((edge - q["b"][3]) if up else (q["b"][1] - edge)) / sp
        dxh = max(lo - q["cx"], q["cx"] - hi, 0) / sp
        if not st:
            if dxh <= side:
                out.append(("head", max(g, 0.0), up, dxh))
            continue
        dx = max(min(lo, st[1]) - q["cx"], q["cx"] - max(hi, st[1]), 0) / sp
        tg = ((st[2] - q["b"][3]) if up else (q["b"][1] - st[2])) / sp
        if tg >= -.6:
            if dx <= side:
                out.append(("tip", max(tg, 0.0), up, dx))
        elif dxh <= .3:
            out.append(("stem", max(min(g, -tg), 0.0), up, dxh))
    return min(out, key=lambda t: t[1]) if out else None


def seats(q: Dict[str, Any], ev: Sequence[Dict[str, Any]], sp: float) -> List[Tuple[float, Tuple[str, float, bool, float], Dict[str, Any]]]:
    """The notes a staccato or wedge could belong to, nearest first: (cost, its place, the note)."""
    c = []
    for e in ev:
        if e["x1"] < q["cx"] - 1.6 * sp or e["x0"] > q["cx"] + 1.6 * sp:
            continue
        z = place(q, e, sp)
        if not z or z[1] > REACH[z[0]]:
            continue
        away = bool(q.get("point")) and q["point"] != ("dn" if z[2] else "up")
        c.append((z[1] + PENALTY[z[0]] + (1.0 if away else 0.0), z, e))
    c.sort(key=lambda t: t[0])
    return c


def accent_seats(q: Dict[str, Any], ev: Sequence[Dict[str, Any]], sp: float) -> List[Tuple[float, Tuple[str, float, bool, float], Dict[str, Any]]]:
    """The notes an accent could belong to, cheapest first: over or under the heads; past the stem's end or beside the stem costs more."""
    c = []
    for e in ev:
        lo, hi = min(e["Xs"]), max(e["Xs"])
        for up in (True, False):
            edge, st = (e["T"], e["up"]) if up else (e["B"], e["dn"])
            if (q["cy"] > edge) if up else (q["cy"] < edge):
                continue
            dx, end, z = max(lo - q["cx"], q["cx"] - hi, 0) / sp, edge, "head"
            if st:
                dx, end, z = min(dx, abs(st[1] - q["cx"]) / sp), st[2], "tip"
            g = ((end - q["b"][3]) if up else (q["b"][1] - end)) / sp
            if g < -.6:
                z, g = "stem", min(((edge - q["b"][3]) if up else (q["b"][1] - edge)) / sp, 99)
            if dx > ACCENT_SIDE or g > ACCENT_REACH:
                continue
            cost = max(g, 0) + 1.2 * dx + (1.3 if z != "head" else 0)
            c.append((cost, (z, round(g, 2), up, round(dx, 2)), e))
    c.sort(key=lambda t: t[0])
    return c


def trill_seats(q: Dict[str, Any], ev: Sequence[Dict[str, Any]], sp: float) -> List[Tuple[float, Tuple[str, float, bool, float], Dict[str, Any]]]:
    """The notes under a trill, nearest first."""
    c = []
    for e in ev:
        dx, g = abs(e["X"] - q["cx"]) / sp, (e["T"] - q["cy"]) / sp
        if dx < TRILL_SIDE and 0 < g < TRILL_REACH:
            c.append((g, ("head", round(g, 2), True, round(dx, 2)), e))
    c.sort(key=lambda t: t[0])
    return c


def seats_of(q: Dict[str, Any], ev: Sequence[Dict[str, Any]], sp: float) -> List[Tuple[float, Tuple[str, float, bool, float], Dict[str, Any]]]:
    return accent_seats(q, ev, sp) if q["kind"] == "accent" else trill_seats(q, ev, sp) if q["kind"] == "trill" else seats(q, ev, sp)


def columns_near(q: Dict[str, Any], ev: Sequence[Dict[str, Any]], sp: float) -> List[int]:
    """The notes (by their number on the page) any rule here could give this mark to, once heads are refused: every column in its width, in reach."""
    far = TRILL_REACH if q["kind"] == "trill" else ACCENT_REACH if q["kind"] == "accent" else 2.2
    out = []
    for i, e in enumerate(ev):
        if e["x1"] < q["cx"] - 1.6 * sp or e["x0"] > q["cx"] + 1.6 * sp:
            continue
        top, foot = (e["up"][2] if e["up"] else e["T"]), (e["dn"][2] if e["dn"] else e["B"])
        if top - (far + .5) * sp <= q["cy"] <= foot + (far + .5) * sp:
            out.append(i)
    return out


def bind(marks: Sequence[Dict[str, Any]], ev: Sequence[Dict[str, Any]], sp: float) -> List[Dict[str, Any]]:
    """Each mark's note. One result per mark, in the marks' order: `{note: index into ev or None, zone, gap, side, over, cost, others}`; a mark whose note
    already holds a nearer one of its kind gets `second=True` with that note; an accent that could as well be another note's carries that note as `either_or`."""
    at = {id(e): i for i, e in enumerate(ev)}
    res: List[Dict[str, Any]] = []
    all_seats = [seats_of(q, ev, sp) for q in marks]

    def answer(s: Optional[Tuple[float, Tuple[str, float, bool, float], Dict[str, Any]]], c: Sequence[Any]) -> Dict[str, Any]:
        if s is None:
            return dict(note=None, others=[])
        cost, z, e = s
        return dict(note=at[id(e)], cost=round(float(cost), 2), zone=z[0], gap=round(float(z[1]), 2), over=bool(z[2]), side=round(float(z[3]), 2),
                    others=[[at[id(t[2])], round(float(t[0]), 2)] for t in c if t[2] is not e][:3])
    for q, c in zip(marks, all_seats):
        res.append(answer(c[0] if c else None, c) if q["kind"] != "accent" else dict(note=None, others=[]))
    A = [i for i, q in enumerate(marks) if q["kind"] == "accent"]
    if A and len(ev):
        import numpy as np
        from scipy.optimize import linear_sum_assignment
        two = {}                                        # an accent with a note on both sides -> (the seat under it, the seat over it)
        for i in A:
            under = next((s for s in all_seats[i] if s[1][2]), None)        # `over` True: the mark stands over the note
            over = next((s for s in all_seats[i] if not s[1][2]), None)
            if under and over and under[2] is not over[2]:
                two[i] = (under, over)
        plain = {}                                      # an accent the distance does tell -> (does it stand over its note?, is that note stemmed up?, its page and system)
        for i in A:
            if all_seats[i] and not (i in two and abs(two[i][0][0] - two[i][1][0]) <= ACCENT_TIE):
                e = all_seats[i][0][2]
                k = staff_of(e)
                if k and bool(e["up"]) != bool(e["dn"]):
                    plain[i] = (all_seats[i][0][1][2], bool(e["up"]), k[:2])
        tied: Dict[int, Tuple[int, int]] = {}           # a doubtful accent -> the two notes it could be for
        for i, (under, over) in two.items():
            if abs(under[0] - over[0]) > ACCENT_TIE:
                continue
            tied[i] = (at[id(under[2])], at[id(over[2])])
            k = staff_of(under[2])
            col = [plain[j] for j in plain if k and plain[j][2] == k[:2] and abs(marks[j]["cx"] - marks[i]["cx"]) <= COLUMN_WIDTH * sp]

            def like(e: Dict[str, Any], stands_over: bool) -> int:        # accents of the column on notes stemmed like this one: on this side of theirs, less on the other
                if bool(e["up"]) == bool(e["dn"]):
                    return 0
                return sum(1 if o == stands_over else -1 for o, up, _k in col if up == bool(e["up"]))
            for_under, for_over = like(under[2], True), like(over[2], False)
            if for_under != for_over:
                near, far = (under, over) if for_under > for_over else (over, under)
                if near[0] >= far[0]:                  # the distance alone would give it to the other one
                    all_seats[i] = sorted([(far[0] - .01,) + tuple(near[1:])] + [s for s in all_seats[i] if s is not near], key=lambda t: t[0])
        C = np.full((len(A), len(ev) + len(A)), 50.0)
        S: Dict[Tuple[int, int], Any] = {}
        for r, i in enumerate(A):
            C[r, len(ev) + r] = ACCENT_ALONE
            for s in all_seats[i]:
                j = at[id(s[2])]
                if s[0] < C[r, j]:
                    C[r, j], S[(r, j)] = s[0], s
        for r, j in zip(*linear_sum_assignment(C)):
            res[A[r]] = answer(S.get((int(r), int(j))), all_seats[A[r]])
        worn = {res[i]["note"] for i in A}
        for i, pair in tied.items():
            j = pair[1] if res[i]["note"] == pair[0] else pair[0]
            if res[i]["note"] in pair and j not in worn:
                res[i]["either_or"] = j
    # two dots claim one note: the one that has another note about as near goes to that one (Brahms p4, horn bar 68: a dot over one note's stem end and under the
    # next staff's head), so neither is lost
    short = [i for i, q in enumerate(marks) if q["kind"] in ("staccato", "staccatissimo")]
    for _ in short:
        wearer: Dict[int, List[int]] = {}
        for i in short:
            if res[i]["note"] is not None:
                wearer.setdefault(res[i]["note"], []).append(i)
        moves = [(s[0] - res[i]["cost"], i, s) for n, w in wearer.items() if len(w) > 1 for i in w for s in all_seats[i] if at[id(s[2])] not in wearer]
        moves = [m for m in moves if m[0] <= SHARE_COST]
        if not moves:
            break
        _c, i, s = min(moves, key=lambda m: (m[0], m[1]))
        res[i] = answer(s, all_seats[i])
    # a dot and a wedge are one kind: a note is short once
    best: Dict[Tuple[str, int], int] = {}
    for i, (q, a) in enumerate(zip(marks, res)):
        if a["note"] is None:
            continue
        k = ("short" if q["kind"] in ("staccato", "staccatissimo") else q["kind"], a["note"])
        j = best.get(k)
        if j is None:
            best[k] = i
        elif a["cost"] < res[j]["cost"]:
            res[j]["second"], best[k] = True, i
        else:
            a["second"] = True
    return res
