"""ROADMAP 2.543 STEP 0, the other half: a box that APPEARS in the +1 pass beside the head (an accidental, a ledger line or a head
the first pass did not draw), which one observation per FIRST-PASS box cannot file. Window: head x0 - 2 sp .. x1 + 0.5 sp, head
centre +- 1.5 sp; classes accidental*, ledgerLine, notehead*, rest*. Production boxes only, matched by place (IoU >= 0.5).

    python3 benchmarks/second-look-2543-2026-12/step0_appear.py WORK STEP0.json
"""
import collections, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import step0 as S0

work = pathlib.Path(sys.argv[1]); rows = json.load(open(sys.argv[2]))["rows"]
KINDS = ("accidental", "ledgerLine", "notehead", "rest")
for plate in ("litolff", "brahms"):
    base, arm = S0.boxes(S0.load(work / ("%s.base1.gathered.record.json" % plate))), S0.boxes(S0.load(work / ("%s.xp1.gathered.record.json" % plate)))
    bi, ai = S0.index_by_staff(base), S0.index_by_staff(arm)
    u = S0.UNIT[plate]
    for r in rows:
        if r["plate"] != plate or not r.get("host") or not r.get("own"):
            continue
        own = base.get(r["host"]); pre = S0.staff_prefix(r["host"])
        x0, y0, x1, y1 = own["box"]; cy = (y0 + y1) / 2
        app = []
        for c in ai[pre]:
            if not c["cls"].startswith(KINDS):
                continue
            ccx, ccy = (c["box"][0] + c["box"][2]) / 2, (c["box"][1] + c["box"][3]) / 2
            if not (x0 - 2 * u <= ccx <= x1 + 0.5 * u and abs(ccy - cy) <= 1.5 * u):
                continue
            if max((S0.iou(c["box"], b["box"]) for b in bi[pre]), default=0) < S0.IOU_MIN:
                app.append(c["cls"])
        r["appear"] = app
have = [r for r in rows if r.get("host") and r.get("own")]
for kind in ("all", "pitch"):
    rs = [r for r in have if kind == "all" or r["kind"] == kind]
    print(kind, "appear only", json.dumps(S0.two(rs, lambda r: bool(r["appear"]))))
    print(kind, "lost or appear", json.dumps(S0.two(rs, lambda r: bool(r["appear"]) or S0.label(r, "own+acc+ledger"))))
    print(kind, "own lost or appear", json.dumps(S0.two(rs, lambda r: bool(r["appear"]) or S0.label(r, "own"))))
