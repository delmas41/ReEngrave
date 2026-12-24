"""ROADMAP 2.637 round 1 -- the four values of a tie or slur re-derived from INK ONLY, outside the pipeline (OURS, a dry run).

(1) the curve's two ends: the page-wide run's own traced ink end (`page_arc.core_ends`, where its own line stops: GATHER `cv_page_arcs`).
(2) the head each end belongs to: the head whose INK lies nearest the end's ink (the head's ink = the dark pixels its box identifies, less the
    staff lines and the arc's own line); two heads about equally near -> silent ("we don't choose", Sean 2026-11-15); a head standing wholly on
    the arc's far side is not its note ("an arc is OVER its notes"); one head's ink boxed twice is one head (the two boxes' ink is the same ink).
(3) the line or space each head stands on: only a place READ FROM THE HEAD'S INK and filed by an existing reader -- 2.614 (a half-note head read
    along its stem), 2.593 (`head_place_from_ink`), the far-head ledger count (2.56 / 2.635 A, the ledger lines' ink). None filed -> silent.
(4) tie or slur: the two heads on the same line or space -> same; else different. Never from the gap between two box centres.
Sizes come from the page's own ink: the staff space (`space_page_px` of the run, the page's own staff lines); "about equally near" = half a space
(the binder's own `BIND_COLUMN_MARGIN_SPACES`, beside the rule)."""
import json, math, collections
import numpy as np

S = '/private/tmp/claude-501/s/939606582134/scratchpad'
RAS = S + '/l2631/r3/ras'
MARGIN_SPACES = 0.5          # "about equally near" (arc_claim.BIND_COLUMN_MARGIN_SPACES)
DARK = 128


def load_facts(path):
    f = json.load(open(path))
    V = collections.defaultdict(list)
    for v in f['verdicts']:
        V[v['quantity']].append(v)
    O = collections.defaultdict(list)
    for o in f['observations']:
        O[o['quantity']].append(o)
    return V, O


class Page:
    def __init__(self, plate, page, V, O):
        self.page = page
        z = np.load('%s/%s.p%d.npz' % (RAS, plate, page))
        self.gray = z['gray']
        pre = 'glyph/%d/' % page
        self.heads = {}
        for o in O['glyph_box']:
            s = o['subject']
            if not s.startswith(pre):
                continue
            d = o.get('detail') or {}
            cat = d.get('category') or str(o['value'][0])
            if not (str(cat).startswith('notehead')):
                continue
            b = d.get('bbox_page_px')
            if b and len(b) == 4:
                self.heads[s] = [float(x) for x in b]
        self.lines = {}
        for o in O['staff_lines']:
            if o['subject'].startswith('staff/%d/' % page):
                self.lines[o['subject']] = [float(y) for y in o['value']]
        self.refused = set()
        for v in V['notehead_is_not_a_notehead']:
            if v['subject'].startswith(pre) and v['outcome'] == 'decided' and v['value'] is True:
                self.refused.add(v['subject'])
        # (3) the places read from ink
        self.place = {}
        self.place_src = {}
        self.cands = {}
        for v in V['notehead_position']:
            if v['subject'].startswith(pre):
                if v['outcome'] == 'decided' and v['value'] is not None:
                    self.place[v['subject']] = int(v['value']); self.place_src[v['subject']] = 'ledger'
                else:
                    self.place_src.setdefault(v['subject'], 'far_unread')
        for o in O['notehead_staff_position_ink']:
            s = o['subject']
            d = o.get('detail') or {}
            if s.startswith(pre) and s not in self.place and d.get('head_place_from_ink') is not None:
                # round 2: the pipeline's own accessor (`head_place_second.plain_step_of`): a reading with two candidates, or one its box
                # disagrees with, is a NARROWING, not a place -- round 1 took it as a place (Bassoons 36)
                if 'head_place_box_disagrees' in d or d.get('head_place_candidates'):
                    self.cands[s] = sorted(set(int(v) for v in (d.get('head_place_candidates') or [d['head_place_from_ink']])))
                    self.place_src.setdefault(s, 'ink_narrowed')
                else:
                    self.place[s] = int(d['head_place_from_ink']); self.place_src[s] = 'ink_place'
        for v in V['half_note_head_place']:
            s = v['subject']
            if not s.startswith(pre) or self.place_src.get(s) == 'ledger':
                continue
            o = v['outcome']; d = v.get('detail') or {}
            p = None
            if o == 'decided' and v['value'] is not None:
                p = int(v['value'])
            elif o == 'abstained' and v.get('reason') == 'half_note_accidental_unbound' and d.get('place_read') is not None:
                p = int(d['place_read'])
            if p is not None:
                self.place[s] = p; self.place_src[s] = 'half_note_head_ink'
        self.sp_of = {}
        self._ink = {}

    def staff_heads(self, sys_, st):
        pre = 'glyph/%d/%d/%d/' % (self.page, sys_, st)
        return [k for k in self.heads if k.startswith(pre) and k not in self.refused]

    def head_ink(self, key, arc_band, sp):
        if arc_band is None:
            c = self._ink.get(key)
            if c is None:
                c = self._ink[key] = self._head_ink(key, None, sp)
            return c
        return self._head_ink(key, arc_band, sp)

    def _head_ink(self, key, arc_band, sp):
        """the dark pixels the head's box identifies, less its staff's lines (a band of the page's own line thickness) and the arc's own line"""
        x0, y0, x1, y1 = self.heads[key]
        X0, Y0, X1, Y1 = int(math.floor(x0)), int(math.floor(y0)), int(math.ceil(x1)), int(math.ceil(y1))
        g = self.gray[max(Y0, 0):Y1 + 1, max(X0, 0):X1 + 1]
        m = g < DARK
        st = 'staff/%s' % '/'.join(key.split('/')[1:4])
        lt = max(1.0, 0.1 * sp)          # a staff line's half thickness ~ a tenth of a space: the lines are removed only where the head's own rows are thinner than the head
        for ly in self.lines.get(st, ()):
            r0, r1 = int(round(ly - lt - Y0)), int(round(ly + lt - Y0))
            for r in range(max(r0, 0), min(r1 + 1, m.shape[0])):
                # a staff line row: keep only the columns where the ink stands above and below the line too (the head's own ink across the line)
                above = m[max(r0 - 1, 0)] if r0 - 1 >= 0 else np.zeros(m.shape[1], bool)
                below = m[min(r1 + 1, m.shape[0] - 1)] if r1 + 1 < m.shape[0] else np.zeros(m.shape[1], bool)
                m[r] = m[r] & (above | below)
        ys, xs = np.nonzero(m)
        pts = np.stack([xs + max(X0, 0), ys + max(Y0, 0)], 1).astype(float)
        if arc_band is not None and len(pts):
            keep = np.ones(len(pts), bool)
            for (ax, ay, half) in arc_band:
                keep &= ~((np.abs(pts[:, 0] - ax) <= 6) & (np.abs(pts[:, 1] - ay) <= 2 * half + 2.0))
            pts = pts[keep]
        return pts


def side_of(run):
    s = run.get('sagitta_spaces')
    if s is None:
        return None
    return 'above' if s < 0 else 'below'


def pool_of(P, sys_, st, side, ex, ey, sp):
    """the arc's own staff; where every head of it near the end stands on the arc's far side, the neighbouring staff on the arc's notes side
    ("an arc is OVER its notes": a cup's notes stand above it, a cap's below)"""
    own = P.staff_heads(sys_, st)
    def far(k):
        x0, y0, x1, y1 = P.heads[k]
        return (side == 'above' and y1 < ey - 0.25 * sp) or (side == 'below' and y0 > ey + 0.25 * sp)
    near = [k for k in own if abs((P.heads[k][0] + P.heads[k][2]) / 2 - ex) <= 3 * sp]
    if near and all(far(k) for k in near) and side in ('above', 'below'):
        nb = st + (1 if side == 'above' else -1)
        if nb >= 0:
            return P.staff_heads(sys_, nb)
    return own


def bind_end_by_ink(P, run, end_xy, staff_key, sp, usable=None):
    """(2), OURS: the arc ends at the note whose head INK lies nearest its own ink end (in time: the nearest column); in a chord, at the member whose
    ink stands nearest the end's height. NEVER: a note on the arc's far side (an arc is OVER its notes); two columns about equally near (half a
    space, the binder's margin); two members about equally near the end's height (a quarter space: half a line-or-space). One head's ink boxed
    twice is one head. Sizes: the staff space of the run's own page."""
    sys_, st = [int(x) for x in staff_key.split('/')[2:4]]
    side = side_of(run)
    half = 0.5 * float(run.get('thickness_spaces') or 0.15) * sp
    band = [(float(x), float(y), half) for x, y in run['points']]
    ex, ey = end_xy
    cands = []
    for k in pool_of(P, sys_, st, side, ex, ey, sp):
        if usable is not None and not usable(k):
            continue
        x0, y0, x1, y1 = P.heads[k]
        if abs((x0 + x1) / 2 - ex) > 12 * sp:
            continue
        allp = P.head_ink(k, None, sp)
        pts = P.head_ink(k, band, sp)
        if len(allp) < 0.25 * (x1 - x0) * (y1 - y0) or len(pts) < 0.1 * (x1 - x0) * (y1 - y0):
            continue          # a box with too little ink is no head's ink; a box whose ink is nearly all the arc's own line is the arc
        d = np.sqrt(((pts - [ex, ey]) ** 2).sum(1))
        top, bot = pts[:, 1].min(), pts[:, 1].max()
        far = (side == 'above' and bot < ey - 0.25 * sp) or (side == 'below' and top > ey + 0.25 * sp)
        cands.append(dict(key=k, d=float(d.min()), far=far, ink=pts, cx=float(pts[:, 0].mean()), cy=float(pts[:, 1].mean()),
                          xa=float(pts[:, 0].min()), xb=float(pts[:, 0].max())))
    near = [c for c in cands if not c['far']]
    if not near:
        return None, ('nearest_head_on_far_side' if cands else 'no_head_ink_near')
    near.sort(key=lambda c: c['d'])
    best = near[0]
    if cands and min(cands, key=lambda c: c['d'])['far'] and min(cands, key=lambda c: c['d'])['d'] < best['d'] - MARGIN_SPACES * sp:
        pass          # a far-side head nearer than every note: not this arc's note; the nearest note-side head still answers
    # the column: heads whose ink overlaps the best's ink across (ink extents, not boxes)
    def overlaps(a, b):
        return min(a['xb'], b['xb']) - max(a['xa'], b['xa']) > 0.25 * min(a['xb'] - a['xa'], b['xb'] - b['xa'])
    col = [c for c in near if overlaps(c, best)]
    rest = [c for c in near if not overlaps(c, best)]
    if rest and rest[0]['d'] - best['d'] < MARGIN_SPACES * sp:
        return dict(head=best['key'], twins=[best['key']], d=best['d'] / sp, rival=rest[0]['key'], rival_d=rest[0]['d'] / sp), 'two_columns_about_equally_near'
    def same_ink(a, b):
        # one head boxed twice: the boxes hold the same ink, or their inks stand less than a line-or-space apart (half a space) and overlap across
        sa = set(map(tuple, a['ink'].astype(int))); sb = set(map(tuple, b['ink'].astype(int)))
        if len(sa & sb) >= 0.3 * min(len(sa), len(sb)):
            return True
        return abs(a['cy'] - b['cy']) < 0.5 * sp and overlaps(a, b) and abs(a['cx'] - b['cx']) < 0.25 * sp
    # one note per distinct ink in the column; twins (same ink) fold
    notes = []
    for c in sorted(col, key=lambda c: abs(c['cy'] - ey)):
        for n in notes:
            if same_ink(n[0], c):
                n.append(c); break
        else:
            notes.append([c])
    pick = notes[0]
    if len(notes) > 1:
        g = abs(notes[1][0]['cy'] - ey) - abs(pick[0]['cy'] - ey)
        if g < 0.25 * sp:
            return dict(head=pick[0]['key'], twins=[c['key'] for c in pick], d=best['d'] / sp, rival=notes[1][0]['key'], member_gap=g / sp), 'two_members_about_equally_near'
    return dict(head=pick[0]['key'], twins=[c['key'] for c in pick], d=min(c['d'] for c in pick) / sp, column=len(notes),
                rival=rest[0]['key'] if rest else None, rival_d=(rest[0]['d'] / sp) if rest else None), None


def place_of(P, keys):
    """(3): the ink-read place of a head (any of its twin boxes); conflicting ink places among twins -> silent"""
    got = {P.place[k] for k in keys if k in P.place}
    srcs = sorted({P.place_src[k] for k in keys if k in P.place})
    if len(got) == 1:
        return got.pop(), srcs
    if len(got) > 1:
        return None, ['twins_disagree'] + srcs
    return None, sorted({P.place_src.get(k, 'no_ink_place') for k in keys})


def one_head(P, a, b, sp):
    """for the comparison only: two boxes name one written note when their inks share pixels and the same line or space was read for both
    (or their inks are mostly the same ink)"""
    if a == b:
        return True
    if a not in P.heads or b not in P.heads:
        return False
    ia = set(map(tuple, P.head_ink(a, None, sp).astype(int))); ib = set(map(tuple, P.head_ink(b, None, sp).astype(int)))
    if not ia or not ib:
        return False
    sh = len(ia & ib)
    if a in P.place and b in P.place and P.place[a] != P.place[b]:
        return False
    return sh >= 0.6 * min(len(ia), len(ib))
