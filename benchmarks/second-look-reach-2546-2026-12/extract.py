"""2.546 step 1: pull the compact per-arm data out of the saved 2.535 gathered records (READ ONLY inputs). STAGED GATHER rows only; no page read.
    python3 extract.py WORK OUTDIR
For each plate/arm: every glyph_box row (reader, subject, class, confidence, page box) on the counted pages; for BASE also every cv_stroke of those
pages with whether the stroke_owner verdict of its cell owns it, holds it contested, or leaves it unowned."""
import json, pickle, sys, pathlib, collections
WORK, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
PAGES = {"litolff": [2, 3], "brahms": [1]}
ARMS = ["base1", "xp1", "xm1", "xp2"]
for plate in PAGES:
    for arm in ARMS:
        p = WORK / ("%s.%s.gathered.record.json" % (plate, arm))
        rec = json.load(open(p))["record"]
        boxes = []
        for o in rec["observations"]:
            if o["quantity"] != "glyph_box":
                continue
            s = o["subject"].split("/")
            if s[0] != "glyph" or int(s[1]) not in PAGES[plate]:
                continue
            bb = (o.get("detail") or {}).get("bbox_page_px")
            if not bb:
                continue
            boxes.append(dict(subject=o["subject"], reader=o["reader"], cls=o["value"][0], conf=o.get("score"), box=bb,
                              cat=(o.get("detail") or {}).get("category")))
        strokes = []
        if arm == "base1":
            owned = {}
            for v in rec["verdicts"]:
                if v["quantity"] == "stroke_owner":
                    owned[v["subject"]] = (set(v["value"].get("owned", [])), set(v["value"].get("contested", [])))
            for o in rec["observations"]:
                if o["quantity"] == "stroke" and o["reader"] == "cv_stroke":
                    s = o["subject"].split("/")
                    if int(s[1]) not in PAGES[plate]:
                        continue
                    cell = "cell/" + "/".join(s[1:5])
                    ordn = int(s[5]) - 375000
                    ow, co = owned.get(cell, (set(), set()))
                    st = "owned" if ordn in ow else ("contested" if ordn in co else "unowned")
                    bb = (o.get("detail") or {}).get("bbox_page_px")
                    if bb:
                        strokes.append(dict(cell=cell, ord=ordn, kind=o["value"], box=bb, state=st))
        pickle.dump(dict(boxes=boxes, strokes=strokes), open(OUT / ("%s.%s.pkl" % (plate, arm)), "wb"))
        print(plate, arm, len(boxes), len(strokes), collections.Counter(b["reader"] for b in boxes), flush=True)
        del rec
