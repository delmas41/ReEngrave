"""usage: l2745_flagskip.py PKL... -- what 2.745 r2's "flag box with no ink of its own" skip passes over, in bars that reach the mark check"""
import sys, pickle, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from tools.omr.staged.record import Kind, Q, Scope
from tools.omr.staged import inferences as I
seen = []
real = I._a_mark_still_unexplained
def spy(log, cell, beats):
    mine = {m.subject.glyph for b in beats for m in b.members}
    used = {u for b in beats for m in b.members for u in (m.used or ())}
    for r in log.rows(Q.GLYPH_BOX, cell, scope=Scope.SELF_AND_DESCENDANTS):
        v, sub = r.value, r.subject
        if sub.glyph is None or sub.glyph in mine or not str(v[0]).startswith('flag') or any(o.id in used for o in log.rows(Q.FLAG, sub)):
            continue
        if I._ink_of_mark(log, sub) is None:
            d = I._last_detail(log, Q.GLYPH_STROKES, sub)
            box = I._last_detail(log, Q.GLYPH_BOX, sub).get('bbox_page_px')
            from tools.omr.staged.ink_owner import stroke_share_in_box
            share = sorted((round(stroke_share_in_box(e, box), 2), [round(float(x)) for x in e[3:7]]) for e in (d.get('page_ink') or ()) if len(e) >= 7 and not e[2])[::-1][:3]
            owner = log.verdict(Q.GLYPH_OWNER, sub)
            stem = log.rows(Q.FLAG, sub)
            seen.append((sub.to_key(), str(v[0]), round(float(v[1]), 2), 'no_ink_gathered' if not d.get('page_ink') else 'ink_runs_out_of_box',
                         'box', [round(x) for x in box] if box else None, 'shares', share, 'owner', owner and (owner.outcome.name, owner.value),
                         'flag_rows', [(o.value) for o in stem][:2]))
    return real(log, cell, beats)
I._a_mark_still_unexplained = spy
for p in sys.argv[1:]:
    log = pickle.load(open(p, 'rb'))
    for cell in log.subjects(Kind.CELL):
        n = len(seen)
        why, plan = I.dot_other_parts_print(log, cell)
        for s in seen[n:]:
            print(pathlib.Path(p).stem, 'bar', cell.page, cell.system, cell.staff, cell.cell, '->', why or 'FIRES', s, flush=True)
