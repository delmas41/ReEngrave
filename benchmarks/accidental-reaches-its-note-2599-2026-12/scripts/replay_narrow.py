"""2.599 round 3, item 1 (reader level, no gather): the page accidental reader (with the natural rule ON in every arm) replayed on one saved page with the
earlier claims as filed (BASE), with every BARLINE claim narrowed to its barline's own measured ink (`barline_ink.page_pieces`: the rule's columns; a claim
whose barline ink is not found keeps its rectangle, counted), and with every WORD claim narrowed to its letters' ink (a word holds only the strokes lying
wholly inside its rectangle; a stroke that crosses its edge is not a letter of it). Writes each arm's claims, the strokes each narrowing frees, and those
freed strokes' kinds and the detector boxes they sit in (the cost to any other reader that consults the claim).
usage: replay_narrow.py PAGE PLATE SLICE OUT"""
import sys, os, json, time
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
from tools.omr.staged import lane_report as LR, cell_map as CM, gather as G, page_accidental_ink as PAI, page_strokes as PST, barline_columns as BCOL
from tools.omr.staged import claim_order_replay as COR, barline_ink as BI
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import record as R
from tools.omr.staged.record import Q, Scope

page, plate, RECP, OUT = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
t0 = time.time()
rec = json.load(open(RECP))["record"]
rec = {k: [o for o in rec.get(k, []) if o["subject"] == "document" or o["subject"].split("/")[1:2] == [str(page)]] for k in ("observations", "abstentions")}
rec["verdicts"] = []
pdf = LR.LIB / LR.PLATES[plate]["pdf"]
[(pws, cells)] = CM.load_prepared(pdf, [page])
local = G._system_local(pws.staves)
det = COR.detections_from_rows(rec, cells, local)
pm = PST.map_page(pws, cells, local, det, BCOL.fit_columns(pws) or None)
log, _ = RR.rebuild_gather(rec)
sub = R.page(page)
LATER = {"head", "accidental_ink", "stem", "beam", "flag", "rest", "dot", "articulation"}

# the claims with their owners (as `earlier_claims` reads them)
areas, ids = [], []
for r in log.rows(Q.CLAIMED_AREA, sub, scope=Scope.SELF_AND_DESCENDANTS):
    d = r.detail or {}
    own = str(d.get("owner") or "")
    if own == PAI.OWNER or own in LATER:
        continue
    v = r.value
    if d.get("unit") == "area" and d.get("standing", "READ") == "READ" and isinstance(v, (list, tuple)) and len(v) == 4:
        areas.append((own, tuple(float(t) for t in v), r.subject.to_key()))
    for o in d.get("page_strokes") or ():
        if isinstance(o, int):
            ids.append(int(o))
pieces = BI.page_pieces(pws, local)
staff_of = {v: k for k, v in local.items()}          # (system, staff) -> page staff index


def narrow_bar(own, rect, skey):
    """a barline claim narrowed to its barline's measured ink (rule columns) within the rectangle's x span, on its own staff"""
    parts = skey.split("/")
    si = staff_of.get((int(parts[2]), int(parts[3]))) if len(parts) >= 4 else None
    xs = [(r[0], r[1]) for pc in pieces.get(si, ()) for r in pc["rules"] if r[1] >= rect[0] and r[0] <= rect[2]]
    if not xs:
        return None
    return (float(min(a for a, _ in xs)), rect[1], float(max(b for _, b in xs)) + 1.0, rect[3])


def strokes_wholly_in(rect):
    out = []
    for i, s in enumerate(pm.strokes):
        b = PAI._box(s)
        if b[0] >= rect[0] and b[2] <= rect[2] and b[1] >= rect[1] and b[3] <= rect[3]:
            out.append(i)
    return out


heads, boxed, reads = PAI._detector_reads(cells, local, det)


class Shim:
    def rows(self, q, s, scope=None):
        return [r for r in log.rows(q, s, scope=scope) if str((r.detail or {}).get("owner") or "") not in LATER]


sh = Shim()
owners = PAI.earlier_owners(sh, sub)
hdr = PAI.header_claims(sh, sub)
wr = PAI.word_rects(sh, sub)
nat = PAI._detector_naturals(cells, local, det)
sizes = PAI.page_natural_ink(pm.strokes, pm.masks, float(pm.scale), nat, float(pm.sp))
kw = dict(fused=PAI.fused_enabled(), masks=pm.masks, scale=float(pm.scale), barlines=pm.barlines, stroke_staff=PAI.stroke_staves(pm, local),
          letter=PAI.letter_sharp_enabled() and PAI.fused_enabled(), filled_natural=True, natural_sizes=sizes)
arms, freed = {}, {}
bar_kept_rect = 0
for arm in ("base", "bar", "word"):
    rects, extra = [], []
    for own, rect, skey in areas:
        if arm == "bar" and own == "barline":
            n = narrow_bar(own, rect, skey)
            if n is None:
                bar_kept_rect += 1
                rects.append(rect)
            else:
                rects.append(n)
        elif arm == "word" and own == "word":
            extra += strokes_wholly_in(rect)
        else:
            rects.append(rect)
    idl = ids + extra
    held = PAI.held_strokes(pm.strokes, rects, boxed, reads) | set(idl)
    arms[arm] = dict(held=held, found=PAI.read_page(pm.strokes, float(pm.sp), heads, boxed, rects, reads, idl, hdr, owners, **kw))
# what each narrowing frees, and where those strokes sit
det_boxes = []
for c in cells:
    key = local.get(c.staff_index)
    if key is None:
        continue
    for d in det.get("cell/%d/%d/%d/%d" % (c.page_index, key[0], key[1], c.measure_index), ()):
        pb = G._page_box(c, d)
        if pb is not None:
            det_boxes.append((str(d.smufl_name), tuple(pb), float(d.confidence)))
k = lambda c: (tuple(c["members"]), c["type"], c.get("how"))
res = dict(page=page, bar_claims_kept_rect=bar_kept_rect)
for arm in ("bar", "word"):
    fr = sorted(arms["base"]["held"] - arms[arm]["held"])
    rows = []
    for i in fr:
        s = pm.strokes[i]
        b = PAI._box(s)
        inside = sorted({n for n, db, cf in det_boxes if PAI.share_inside(b, db) >= 0.5})
        rows.append(dict(i=i, kind=s.kind, len=round(float(s.length_sp), 2), box=[round(v) for v in b], det=inside))
    base, now = {k(c) for c in arms["base"]["found"][0]}, {k(c) for c in arms[arm]["found"][0]}
    res[arm] = dict(freed=rows, gained=[c for c in arms[arm]["found"][0] if k(c) not in base],
                    lost=[c for c in arms["base"]["found"][0] if k(c) not in now])
json.dump(res, open(OUT, "w"), default=str)
print("page", page, "barline claims with no measured ink (kept)", bar_kept_rect,
      {a: (len(res[a]["freed"]), len(res[a]["gained"]), len(res[a]["lost"])) for a in ("bar", "word")}, round(time.time() - t0), "s", flush=True)
