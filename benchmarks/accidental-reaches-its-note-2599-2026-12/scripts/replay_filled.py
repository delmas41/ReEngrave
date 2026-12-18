"""2.599 part B, reader level: the by-ink accidental reader replayed on one saved page with `filled_natural` OFF and ON (same inputs, same tree), and
every group the new finder looked at, with its measures and its refusal word. Optionally cuts real regions for the test fixture.
usage: replay_filled.py PAGE PLATE SLICE_RECORD OUT [CUT_SPEC.json]"""
import sys, os, json, time
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
from tools.omr.staged import lane_report as LR, cell_map as CM, gather as G, page_accidental_ink as PAI, page_strokes as PST, barline_columns as BCOL
from tools.omr.staged import claim_order_replay as COR
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import record as R

page, plate, RECP, OUT = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
CUT = sys.argv[5] if len(sys.argv) > 5 else None
t0 = time.time()
rec = json.load(open(RECP))["record"]
rec = {k: [o for o in rec.get(k, []) if o["subject"] == "document" or o["subject"].split("/")[1:2] == [str(page)]] for k in ("observations", "abstentions")}
rec["verdicts"] = []
pdf = LR.LIB / LR.PLATES[plate]["pdf"] if plate in LR.PLATES else __import__("pathlib").Path(plate)   # a plate name, or a PDF path (a third publisher)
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
owners = PAI.earlier_owners(sh, sub)
hdr = PAI.header_claims(sh, sub)
wr = PAI.word_rects(sh, sub)
nat = PAI._detector_naturals(cells, local, det)
kw = dict(fused=PAI.fused_enabled(), masks=pm.masks, scale=float(pm.scale), barlines=pm.barlines, stroke_staff=PAI.stroke_staves(pm, local),
          letter=PAI.letter_sharp_enabled() and PAI.fused_enabled(), word_rects=wr)
off, r_off = PAI.read_page(pm.strokes, float(pm.sp), heads, boxed, rects, reads, ids, hdr, owners, **kw)
feats = []
on, r_on = PAI.read_page(pm.strokes, float(pm.sp), heads, boxed, rects, reads, ids, hdr, owners, filled_natural=True, naturals=nat, features=feats, **kw)
key = lambda c: (tuple(c["members"]), c["type"])
k_off = {key(c) for c in off}
k_on = {key(c) for c in on}
sizes = PAI.page_natural_ink(pm.strokes, pm.masks, float(pm.scale), nat, float(pm.sp))
out = dict(page=page, sp=float(pm.sp), naturals_boxed=len(nat), natural_sizes=sizes, ref=PAI.natural_size_of_page(sizes),
           off=off, on=on, gained=[c for c in on if key(c) not in k_off], lost=[c for c in off if key(c) not in k_on],
           reasons_on={k: v for k, v in r_on.items() if k.startswith("filled_natural")}, features=feats)
json.dump(out, open(OUT, "w"), default=str)
print("page", page, "naturals boxed", len(nat), "ref", out["ref"], "gained", len(out["gained"]), "lost", len(out["lost"]), out["reasons_on"], round(time.time() - t0), "s",
      flush=True)
if CUT:
    import numpy as np
    spec = json.load(open(CUT))
    regs = [r for r in spec if r["page"] == page]
    if regs:
        arrays, meta = {}, {}
        for rg in regs:
            x0, y0, x1, y1 = rg["box"]
            sel = [i for i, s in enumerate(pm.strokes) if PAI._box(s)[0] < x1 and PAI._box(s)[2] > x0 and PAI._box(s)[1] < y1 and PAI._box(s)[3] > y0]
            idx = {i: n for n, i in enumerate(sel)}
            st = []
            for n, i in enumerate(sel):
                s = pm.strokes[i]
                mk, mx, my = pm.masks[i]
                arrays["%s__mask%d" % (rg["name"], n)] = np.asarray(mk).astype(bool)
                st.append(dict(kind=s.kind, box=[float(v) for v in s.box], length_sp=float(s.length_sp), area_sp2=float(getattr(s, "area_sp2", 0) or 0),
                               fill=float(getattr(s, "fill", 0) or 0), thickness_sp=float(getattr(s, "thickness_sp", 0) or 0),
                               hole_share=float(getattr(s, "hole_share", 0) or 0), staff_space_local=float(s.staff_space_local or pm.sp),
                               touches=[[idx[int(j)], float(c)] for j, c in (s.touches or []) if int(j) in idx],
                               joined_to=[[idx[int(j)], w] for j, w in (s.joined_to or []) if int(j) in idx], page_ordinal=i, mask_xy=[int(mx), int(my)],
                               staff=list(PAI.stroke_staves(pm, local)[i]) if PAI.stroke_staves(pm, local)[i] else None))
            inside = lambda b: b[0] < x1 and b[2] > x0 and b[1] < y1 and b[3] > y0
            held = PAI.held_strokes(pm.strokes, rects, boxed, reads) | set(ids)
            meta[rg["name"]] = dict(sp=float(pm.sp), scale=float(pm.scale), strokes=st, heads=[[list(h.box), h.conf, h.key] for h in heads if inside(h.box)],
                                    boxed=[list(b) for b in boxed if inside(b)], reads=[list(b) for b in reads if inside(b)], rects=[list(b) for b in rects if inside(b)],
                                    held_ids=[idx[i] for i in held if i in idx], header=[list(b) for b in hdr if inside(b)],
                                    owners={str(idx[int(k)]): v for k, v in owners.items() if int(k) in idx},
                                    barlines=[b for b in pm.barlines if inside(b["box"])], naturals_page=[list(b) for b in nat],
                                    natural_sizes=sizes, note=rg.get("note", ""))
        np.savez_compressed(os.path.join(os.path.dirname(OUT), "cut_p%d.npz" % page), meta=json.dumps(meta, default=str), **arrays)
        print("cut", len(regs), "regions")
