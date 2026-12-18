"""2.599 round 4 (reader level, no gather): the page accidental reader replayed on one saved page OFF and ON for the touching-sign reader
(`OMR_ACCIDENTAL_TOUCHING_HEAD`), the natural rule ON in both arms and 2.593's `OMR_HEAD_PLACE_FROM_INK` ON in both (it moves no input of this reader).
Writes both arms' claims, what ON adds and drops, and the touching reader's measures for every head it looked at.
The reader is NOT on the branch (round 4 read nothing; not built): apply data/touching_reader_r4.patch to tools/omr/staged/page_accidental_ink.py first.
usage: replay_touch.py PAGE PLATE SLICE OUT   (PLATE: a lane_report plate name, or a PDF path)"""
import sys, os, json, time, pathlib
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
os.environ["OMR_HEAD_PLACE_FROM_INK"] = "1"
from tools.omr.staged import lane_report as LR, cell_map as CM, gather as G, page_accidental_ink as PAI, page_strokes as PST, barline_columns as BCOL
from tools.omr.staged import claim_order_replay as COR
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import record as R

page, plate, RECP, OUT = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
t0 = time.time()
rec = json.load(open(RECP))["record"]
rec = {k: [o for o in rec.get(k, []) if o["subject"] == "document" or o["subject"].split("/")[1:2] == [str(page)]] for k in ("observations", "abstentions")}
rec["verdicts"] = []
pdf = LR.LIB / LR.PLATES[plate]["pdf"] if plate in LR.PLATES else pathlib.Path(plate)
[(pws, cells)] = CM.load_prepared(pdf, [page])
local = G._system_local(pws.staves)
det = COR.detections_from_rows(rec, cells, local)
pm = PST.map_page(pws, cells, local, det, BCOL.fit_columns(pws) or None)
log, _ = RR.rebuild_gather(rec)
sub = R.page(page)
LATER = {"head", "accidental_ink", "stem", "beam", "flag", "rest", "dot", "articulation"}


class Shim:
    def rows(self, q, s, scope=None):
        return [r for r in log.rows(q, s, scope=scope) if str((r.detail or {}).get("owner") or "") not in LATER]


sh = Shim()
heads, boxed, reads = PAI._detector_reads(cells, local, det)
rects, ids = PAI.earlier_claims(sh, sub)
nat = PAI._detector_naturals(cells, local, det)
sizes = PAI.page_natural_ink(pm.strokes, pm.masks, float(pm.scale), nat, float(pm.sp))
signs = PAI._detector_signs(cells, local, det)
kw = dict(fused=PAI.fused_enabled(), masks=pm.masks, scale=float(pm.scale), barlines=pm.barlines, stroke_staff=PAI.stroke_staves(pm, local),
          letter=PAI.letter_sharp_enabled() and PAI.fused_enabled(), word_rects=PAI.word_rects(sh, sub), filled_natural=True, natural_sizes=sizes, signs=signs)
args = (pm.strokes, float(pm.sp), heads, boxed, rects, reads, ids, PAI.header_claims(sh, sub), PAI.earlier_owners(sh, sub))
off, r_off = PAI.read_page(*args, touching=False, **kw)
tf = []
on, r_on = PAI.read_page(*args, touching=True, touch_features=tf, **kw)
k = lambda c: (tuple(c["members"]), c["type"], tuple(c["box"]))
ko, kn = {k(c) for c in off}, {k(c) for c in on}
res = dict(page=page, off=off, on=on, gained=[c for c in on if k(c) not in ko], lost=[c for c in off if k(c) not in kn], features=tf,
           reasons_on={a: b for a, b in r_on.items() if a.startswith("touching")}, oval_w=PAI.page_head_width(pm.strokes, pm.masks, float(pm.scale), heads, float(pm.sp)),
           sizes=PAI.page_sign_sizes(pm.strokes, pm.masks, float(pm.scale), signs, float(pm.sp)), sp=float(pm.sp))
json.dump(res, open(OUT, "w"), default=str)
print("page", page, "gained", len(res["gained"]), "lost", len(res["lost"]), "looked", len(tf), res["reasons_on"], "oval", res["oval_w"], "sizes", res["sizes"],
      round(time.time() - t0), "s", flush=True)
