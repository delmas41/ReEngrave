"""2.635 A proof arm: re-adjudicate a saved GATHER record on THIS tree and export it (as l2624/r4/g/tr.py does), with the 2.635 GATHER
rows added first when the switch is ON. The far-head step cannot be replayed by claim_order_replay (it runs before the page-wide pass
and the tree's code before it differs from the record's), so the lane's OWN filer `gather._file_off_staff_own_ink` is called here on
the inputs GATHER hands it: every notehead box (`glyph_box` bbox_page_px, its class) whose `notehead_staff_position` rounds to the first
space or ledger 1, its staff's lines (`staff_lines`), the page's own sizes (`page_size` rows) and the page's ink (Otsu of the page
rendered at the record's dpi). It only ADDS rows; the far-head reader's own rows are the record's, unchanged (the gate is the box's).
usage: arm.py TAG ARM RECORD OUTDIR   (ARM on|unset; env OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK set by the caller for on)"""
import gc, json, os, pathlib, pickle, sys, time
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
tag, arm, recp, outd = sys.argv[1:5]
import numpy as np, cv2
from tools.omr.staged import lane_report as L
from tools.omr.staged import export as E
from tools.omr.staged import gather as G
from tools.omr.staged import record as R
from tools.omr.staged.record import Q
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.judged import _QUANTITIES as JQ
from tools.omr.annotate import ledger_grid as LG
from tools.omr import preprocessing as PP
RAS = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r3/ras"
PL = {"imslp575951": "fs"}
t0 = time.time()
r = load_record(recp); rec = r.get("record", r)
prov = r.get("provenance") or {}
args = (prov.get("settings") or {}).get("args") or {}
pdf, dpi = args.get("pdf"), int(args.get("dpi") or 600)
pl = "fs" if "imslp575951" in pdf else "bra"
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
added = {}
if getattr(LG, "off_staff_by_own_ink_enabled", lambda: False)() and not os.environ.get("ARM_NO_INJECT"):
    lines = {}
    for o in rec["observations"]:
        if o["quantity"] == "staff_lines":
            lines[o["subject"]] = [float(y) for y in o["value"]]
    pos_of = {}
    for o in rec["observations"]:
        if o["quantity"] == "notehead_staff_position":
            pos_of[o["subject"]] = o["value"]          # the last row stands, as `rows[-1]` in gather
    boxes = []
    for o in rec["observations"]:
        if o["quantity"] == "glyph_box" and str(o["value"][0]).startswith(G._NOTEHEAD_PREFIX):
            boxes.append((o["subject"], str(o["value"][0]), tuple(float(v) for v in o["detail"]["bbox_page_px"])))
    pages = sorted({int(s.split("/")[1]) for s, _c, _b in boxes})
    for p in pages:
        f = f"{RAS}/{pl}.p{p}.npz"
        if os.path.exists(f):
            z = np.load(f); shp = tuple(z["shape"])
            B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
            gray = np.where(B, 0, 255).astype(np.uint8); del B, z
        else:
            pi = PP.render_page(pdf, p, dpi); gray = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi
        cache = {"census": []}
        G._off_staff_own_ink_page(log, p, gray, cache)
        del gray; gc.collect()
        n = 0
        for s, cls, box in boxes:
            g = R.Subject.from_key(s)
            if g.page != p or s not in pos_of:
                continue
            st = R.staff(g.page, g.system, g.staff).to_key()
            if st not in lines:
                continue
            try:
                pos = int(round(float(pos_of[s])))
            except (TypeError, ValueError):
                continue
            if pos in LG.OFF_STAFF_ASKED_PLACES:
                G._file_off_staff_own_ink(log, g, box, cls, pos, lines[st], None, cache)
                n += 1
        G._file_off_staff_own_ink_census(log, p, cache)
        c = log.rows(Q.OFF_STAFF_BY_OWN_INK, R.page(p))[-1].detail
        added[p] = dict(asked=c["asked"], ledger_1=c["ledger_1"], first_space=c["first_space"], silent=c["silent"])
        del cache; gc.collect()
        print(tag, arm, "page", p, added[p], flush=True)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}; del log; gc.collect()
W = pathlib.Path(outd); W.mkdir(parents=True, exist_ok=True); stem = "%s.%s" % (tag, arm)
obs = result["record"]["observations"]; boxes_ = L.glyph_boxes(obs)
glyph_obs = [o for o in obs if o.get("quantity") == "glyph_box"]
vs = result["record"]["verdicts"]
# the place verdicts and the fact rows, for the whole-record count
_skip_place=(json.dumps(dict(
    place=[v for v in vs if v["quantity"] in ("notehead_position", "pitch")],
    fact=[o for o in obs if o["quantity"] == "off_staff_by_own_ink"],
    fact_abs=[a for a in result["record"]["abstentions"] if a["quantity"] == "off_staff_by_own_ink"],
    added=added or {int(o["subject"].split("/")[1]): {k: o["detail"].get(k) for k in ("asked", "ledger_1", "first_space", "silent")}
                    for o in obs if o["quantity"] == "off_staff_by_own_ink" and o["subject"].startswith("page/")}), default=str))
with L.traced_export():
    xml, report = E.to_musicxml(result)
cp = set(int(p) for p in (args.get("pages") or "").split(",") if p != "")
sym = L.parse_symbols(xml, boxes_)
sym["hosts"] = [h for h in sym["hosts"] if h["page"] is None or not cp or h["page"] in cp]
sym["loose"] = [d for d in sym["loose"] if d.get("page") is None or not cp or d["page"] in cp]
(W / (stem + ".musicxml")).write_text(xml)
(W / (stem + ".extra.json")).write_text(json.dumps([v for v in vs if v["quantity"] in L.EXTRA_QUANTITIES], default=str))
mini = {"observations": glyph_obs, "abstentions": [], "verdicts": [v for v in vs if v["quantity"] in JQ]}
mini["lean_reads"] = L.lean_reads(result["record"], cp)
(W / (stem + ".mini-record.json")).write_text(json.dumps(mini, default=str))
red = report.get("bars_written_red") or {}
out = dict(plate=tag, arm=arm, hosts=sym["hosts"], loose=sym["loose"], red_bars=L._count(red.get("bars") if isinstance(red, dict) else red),
           bars_held_out=L._count(report.get("bars_held_out_sum")), notes_not_written=report.get("notes_not_written_total"),
           red_bar_reasons=L._RBR.restrict(report["red_bar_reasons"], cp), unprinted=sym["unprinted"], part_names=sym.get("part_names"),
           forwards=sym["forwards"], blue_marks=xml.count('color="%s"' % E.GUESS_COLOR))
(W / (stem + ".symbols.json")).write_text(json.dumps(out, default=str))
print(tag, arm, "red", out["red_bars"], "nnw", out["notes_not_written"], "blue", out["blue_marks"], "verdicts", len(vs), "sec", round(time.time() - t0), flush=True)
# ---- l2637: the facts the ink-only dry run reads (slim; evidence lists dropped)
VQ = {"page_arc_binding", "half_note_head_place", "notehead_position", "notehead_is_not_a_notehead", "glyph_owner", "arc_kind", "tie_pair", "arc_owner", "pitch", "arc_is_not_an_arc"}
OQ = {"page_arc", "notehead_staff_position_ink", "notehead_staff_position", "mark_group", "off_staff_by_own_ink", "staff_lines", "system_arc", "cell_staff_space", "cell_box", "page_size", "stem", "accidental_staff_position"}
def slim(x):
    return {k: v for k, v in x.items() if k not in ("evidence", "considered", "supports")}
facts = dict(verdicts=[slim(v) for v in vs if v["quantity"] in VQ],
             observations=[slim(o) for o in obs if o["quantity"] in OQ or (o["quantity"] == "glyph_box" and str(o["value"][0]).split(".")[0] in ("notehead", "noteheadBlack", "noteheadHalf", "noteheadWhole", "stem") or (o["quantity"] == "glyph_box" and ((o.get("detail") or {}).get("category") in ("notehead", "stem"))))])
(W / (stem + ".facts.json")).write_text(json.dumps(facts, default=str))
print(tag, arm, "facts", len(facts["verdicts"]), len(facts["observations"]), flush=True)
