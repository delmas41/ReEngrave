"""Slurs, ties, dynamics and words: what each belongs to."""
from __future__ import annotations

from .music import DYNAMICS, HEAD

TIES = ("clcl", "clc", "ccl")  # a tie is drawn as a closed shape with flat ends; a slur comes to points
NEXT_STAFF = 0.65  # a dynamic this far down the gap is printed over the staff below
BETWEEN = (0.5, 0.8)  # in the middle of the gap, a staff with no note there does not own it


class Slur:
    def __init__(self, start=None, stop=None, over=True):
        self.start, self.stop, self.over = start, stop, over


def _centre(e, sp):
    if not e.heads:
        return e.x + 0.6 * sp
    return (e.heads[0].g.left + e.heads[0].g.right) / 2


def read_curves(reader, bars, carry):
    """Give every curve to the two notes it joins. `carry` holds those that run over a line end."""
    page, system = reader.page, reader.system
    sp = system.staves[0].sp
    last = system.barlines[-1].x_left
    rows = []
    for k in range(len(system.staves)):
        rows.append([e for b in bars for e in b.staves[k].events if e.heads])
    slurs, taken, lost = [], [], []
    todo = [q for q in page.curves if reader.y0 <= (q.y0 + q.y1) / 2 < reader.y1 and not q.segments.startswith("ll")
            and q.x1 > system.staves[0].x0]
    for q in sorted(todo, key=lambda q: q.segments not in TIES):
        reader.used.add(id(q))
        if q.x1 - q.x0 < sp and system.staves[0].x0 + 14 * sp < q.x0 < last - 3 * sp:  # a speck
            lost.append(q)
            continue
        if q.segments in TIES and _tie(q, rows, sp, last, taken, carry):
            continue
        ends = []
        for k, row in enumerate(rows):
            best = [None, None]
            for side, (x, y) in enumerate(((q.x0, q.y0), (q.x1, q.y1))):
                for e in row:
                    dx = min(abs(x - _centre(e, sp)), abs(x - e.stem_x) if e.stem else 99)
                    dy = min([abs(y - h.g.y) for h in e.heads] + ([abs(y - e.y)] if e.stem else []))
                    if dx < 1.7 * sp and dy < 5 * sp:
                        c = dx + 0.5 * dy
                        if best[side] is None or c < best[side][0]:
                            best[side] = (c, e)
            ends.append(best)
        whole = [(a[0] + b[0], a[1], b[1], k) for k, (a, b) in enumerate(ends) if a and b and a[1].x < b[1].x]
        if q.x1 > last - 2 * sp and whole:  # past the last note: it goes on in the next line
            whole = [w for w in whole if q.x1 - max(_centre(w[2], sp), w[2].stem_x) < 0.8 * sp]
        if whole and q.x0 < system.staves[0].x0 + 14 * sp:  # from before the first note: it comes from the line above
            whole = [w for w in whole if w[1] is not rows[w[3]][0] or _centre(w[1], sp) - q.x0 < 1.2 * sp
                     or not carry["slurs"].get(w[3])]
        if whole:
            _, a, b, k = min(whole, key=lambda w: w[0])
            steps = [h.step for h in a.heads]
            after = [e for e in rows[k] if e.x > a.x + 0.5 and not e.grace]
            if steps == [h.step for h in b.heads] and after and after[0] is b and not a.grace \
                    and not ({"staccato", "tenuto"} & set(a.marks + b.marks)):
                for h, g in zip(a.heads, b.heads):  # one note held: a tie drawn with the slur tool
                    h.tie_start = g.tie_stop = True
                continue
            slurs.append((k, Slur(a, b, q.over)))
            continue
        starts = [(a[0], a[1], k) for k, (a, b) in enumerate(ends) if a]
        stops = [(b[0], b[1], k) for k, (a, b) in enumerate(ends) if b]
        if starts and q.x1 > last - 2 * sp:
            _, e, k = min(starts, key=lambda s: s[0])
            s = Slur(e, None, q.over)
            slurs.append((k, s))
            carry["slurs"].setdefault(k, []).append(s)
        elif stops and carry["slurs"].get(min(stops, key=lambda s: s[0])[2]):
            _, e, k = min(stops, key=lambda s: s[0])
            old = carry["slurs"][k]
            s = next((s for s in old if s.over == q.over), old[0])
            old.remove(s)
            s.stop = e
        else:
            lost.append(q)
    for q in lost:
        reader.notes.append((q, "a slur whose notes could not be found"))
    for _, s in slurs:
        s.start.slurs.append(s)
    return slurs


def _sharing(h, rows):
    """A head on two stems is two players' note: it is held by two curves, one over and one under."""
    return [(e, o) for row in rows for e in row for o in e.heads if o.g is h.g]


def _hold(starts, stops, over):
    """Two players to two players, or one to one: all are held. Where only one of two goes on, a curve over is
    the upper player's and a curve under the lower's; the other player is never held."""
    both = len(starts) == len(stops)
    for side, name in ((starts, "tie_start"), (stops, "tie_stop")):
        mine = sorted(side, key=lambda p: (getattr(p[1], name), (p[0].stem == "up") != over))
        for _, o in (side if both else mine[:1]):
            setattr(o, name, True)


def _tie(q, rows, sp, last, taken, carry):
    best = None

    def free(h, end="start"):
        return taken.count((end, id(h.g))) < len(_sharing(h, rows))
    for k, row in enumerate(rows):
        for i, a in enumerate(row):
            for h in a.heads:
                if not free(h) or abs(q.y0 - h.g.y) > 1.7 * sp or abs(q.x0 - _centre(a, sp)) > 2.4 * sp:
                    continue
                for b in row:
                    if b.x <= a.x + 0.5 or abs(q.x1 - _centre(b, sp)) > 2.4 * sp:
                        continue
                    for g in b.heads:
                        if g.step == h.step:
                            c = abs(q.x0 - h.g.right) + abs(q.x1 - g.g.left) + 2 * abs(q.y0 - h.g.y)
                            if best is None or c < best[0]:
                                best = (c, h, g)
    if best:
        _, h, g = best
        _hold(_sharing(h, rows), _sharing(g, rows), q.over)
        taken.append(("start", id(h.g)))
        return True
    for k, row in enumerate(rows):
        for e in row:
            for h in e.heads:
                if q.x1 > last - 2 * sp and abs(q.x0 - _centre(e, sp)) < 2.4 * sp and abs(q.y0 - h.g.y) < 1.7 * sp \
                        and free(h):
                    c = abs(q.y0 - h.g.y)
                    if best is None or c < best[0]:
                        best = (c, h, k)
    if best:
        best[1].tie_start = True
        taken.append(("start", id(best[1].g)))
        carry["ties"].setdefault(best[2], []).append((best[1], _sharing(best[1], rows)))
        return True
    for k, row in enumerate(rows):
        if row and q.x0 > row[0].heads[0].g.left:  # it starts at a note of this line, so it is not from the line above
            continue
        for e in row[:3]:
            for h in e.heads:
                if abs(q.x1 - _centre(e, sp)) < 2.4 * sp and abs(q.y1 - h.g.y) < 1.7 * sp and q.x0 < h.g.left \
                        and (not h.tie_stop or taken.count(("stop", id(h.g))) and free(h, "stop")) \
                        and any((o.letter, o.octave) == (h.letter, h.octave) for o, _ in carry["ties"].get(k, [])):
                    c = abs(q.y1 - h.g.y)
                    if best is None or c < best[0]:
                        best = (c, h, k)
    if best:
        h, k = best[1], best[2]
        old = next(p for p in carry["ties"][k] if (p[0].letter, p[0].octave) == (h.letter, h.octave))
        if not any(o.tie_start and o is not old[0] for _, o in old[1]):
            old[0].tie_start = False  # the line end did not say which of the two players goes on
        _hold(old[1], _sharing(h, rows), q.over)
        taken.append(("stop", id(h.g)))
        carry["ties"][k].remove(old)
        return True
    return False


def staff_of(system, y, far):
    """The staff a mark printed between staves belongs to: the one above, unless it hangs over the one below."""
    above = [k for k, s in enumerate(system.staves) if s.ys[2] < y]
    if not above:
        return 0
    k = above[-1]
    if k + 1 < len(system.staves):
        a, b = system.staves[k].ys[4], system.staves[k + 1].ys[0]
        if (y - a) / (b - a) > far:
            return k + 1
    return k


def _dynamic_marks(letters, sp):
    """The letters that stand side by side are one mark: m f p. Two marks far apart at one height stay two."""
    groups = []
    for g in sorted(letters, key=lambda g: g.left):
        near = [grp for grp in groups if abs(grp[-1].y - g.y) < 0.3 * sp and g.left - grp[-1].right < 0.5 * sp]
        if near:
            near[-1].append(g)
        else:
            groups.append([g])
    return groups


def _dynamic_staff(reader, grp):
    """The staff above, unless it hangs over the one below; never a staff with no note there when the other has one."""
    system, y = reader.system, grp[0].cy
    lower, upper = (staff_of(system, y, far) for far in BETWEEN)
    if lower != upper:
        x = (grp[0].left + grp[-1].right) / 2
        beside = {reader.head_staff(h)[0] for h in reader.glyphs
                  if h.name in HEAD and abs((h.left + h.right) / 2 - x) < 2.5 * system.staves[0].sp}
        if (lower in beside) != (upper in beside):
            return lower if lower in beside else upper
    return staff_of(system, y, NEXT_STAFF)


def _place(reader, bars, k, x):
    """The bar and the moment under a mark: the nearest note or rest of its staff, else of any staff."""
    sp = reader.system.staves[0].sp
    best = None
    for i, b in enumerate(bars):
        for e in b.staves[k].events:
            if e.grace or e.onset is None:
                continue
            d = abs(_centre(e, sp) - x) + (0 if e.heads else 1.5 * sp)  # a word or a dynamic is meant for a note
            if best is None or d < best[0]:
                best = (d, i, e.onset)
    if best and best[0] < 3.2 * sp:
        return best[1], best[2]
    i = next((i for i, b in enumerate(bars) if x < b.x1), len(bars) - 1)
    near = [(abs(_centre(e, sp) - x), e.onset) for s in bars[i].staves for e in s.events
            if not e.grace and e.onset is not None and not e.bar_rest]
    return i, (min(near)[1] if near and min(near)[0] < 2.6 * sp else 0)


def read_directions(reader, bars, header):
    system, page = reader.system, reader.page
    sp = system.staves[0].sp
    groups = _dynamic_marks([g for g in reader.glyphs if g.name in DYNAMICS], sp)
    for grp in groups:
        reader.used.update(map(id, grp))
        k = _dynamic_staff(reader, grp)
        i, t = _place(reader, bars, k, (grp[0].left + grp[-1].right) / 2)
        below = grp[0].cy > system.staves[k].ys[2]
        bars[i].staves[k].directions.append((t, "dynamic", "".join(DYNAMICS[g.name] for g in grp), below))
    boxes = [r for kind, r in page.other if kind == "re"]
    numbers = []
    for w in page.words:
        if not reader.y0 <= w.y0 < reader.y1 or id(w) in reader.used or w.x1 < system.x0 + 2 and w.y1 > system.staves[0].ys[0]:
            continue
        reader.used.add(id(w))
        cx, cy = (w.x0 + w.x1) / 2, (w.y0 + w.y1) / 2
        if w.text.strip().isdigit():
            if any(r[0] - 1 < cx < r[2] + 1 and r[1] - 1 < cy < r[3] + 1 for r in boxes):
                b = min(bars, key=lambda b: abs(b.x0 - cx))
                b.rehearsal = w.text.strip()
            else:
                numbers.append((w.text.strip(), w.x0, w.y0))
            continue
        k = staff_of(system, cy, 0.5)
        top = system.staves[0].ys[0]
        if cy < top and w.size > 2.6 * sp:
            header.append((w.y0, w.x0, w.text, w.size))
            continue
        kind = "tempo" if cy < top and w.size > 2.2 * sp and not w.text.startswith(("Fine", "D.C", "D.S")) else "words"
        i, t = _place(reader, bars, k, cx if w.x1 - w.x0 < 6 * sp else w.x0 + 0.6 * sp)
        bars[i].staves[k].directions.append((t, kind, w.text, cy > system.staves[k].ys[2]))
    # the wavy line after a trill: how far the trill runs
    wave = sorted((g for g in reader.glyphs if g.name == "trill_line"), key=lambda g: (round(g.y), g.x))
    runs = []
    for g in wave:
        reader.used.add(id(g))
        if runs and abs(runs[-1][-1].y - g.y) < 0.5 and g.x - runs[-1][-1].x < 2 * sp:
            runs[-1].append(g)
        else:
            runs.append([g])
    for run in runs:
        k = staff_of(system, run[0].cy, 0.5)
        under = [e for b in bars for e in b.staves[k].events if e.heads and run[0].left - 2.6 * sp < e.x < run[-1].right]
        if not under:
            reader.notes.append((run[0], "a trill line with no note under it"))
            continue
        under[0].marks.append("wave_start")
        under[-1].marks.append("wave_stop")
    return numbers
