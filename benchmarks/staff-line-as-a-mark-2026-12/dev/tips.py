"""Per stem end: is a staff line (the model's core) inside the beam stack the reader measured? and how did the reader read it?"""
import json, glob, collections, numpy as np, sys
import linemodel as M
S = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261210-night"
D = M.D
for pl, p in (('litolff', 4), ('litolff', 10), ('brahms', 4), ('brahms', 5)):
    m = json.load(open(D + f"marks_{pl}_{p}.json"))
    need = {b["stroke"] for b in m["beams"]}
    strokes, pstaff = {}, {}
    for f in glob.glob(f"{S}/{pl}-keyed/*/observations.jsonl"):
        for line in open(f):
            if f'"glyph/{p}/' not in line and f'"staff/{p}/' not in line: continue
            if '"quantity": "stroke"' in line:
                r = json.loads(line)
                if r["id"] in need: strokes[r["id"]] = r
            elif '"quantity": "staff_lines"' in line:
                r = json.loads(line); pstaff[tuple(r["subject"].split("/")[2:4])] = r["detail"]["page_staff_index"]
    raw, er, ca, geo, mods = M.page_models(pl, p)
    sp = geo["sp"]
    cell = {(c["staff"], c["measure"]): c for c in geo["cells"]}
    out = collections.Counter(); ex = collections.defaultdict(list)
    seen = set()
    for b in m["beams"]:
        r = strokes.get(b["stroke"])
        if not r or b["stroke"] in seen: continue
        seen.add(b["stroke"])
        _, _, sy, st, me, _ = r["subject"].split("/")
        ps = pstaff.get((sy, st)); c = cell.get((ps, int(me)))
        if c is None or ps not in mods: continue
        x, y, w, h = r["detail"]["stroke_box"]
        xs = c["rect"][0] + (x + w / 2) / c["up"]
        for end in ("top", "bottom"):
            v = b["value"].get(end)
            if not v or v.get("why") == "no_band_at_tip": continue
            tip = v.get("tip_y")
            if tip is None: continue
            inward = 1 if end == "top" else -1
            lo, hi = sorted((tip - inward * 0.2 * sp, tip + inward * 1.6 * sp))
            online = False
            for ml in mods[ps]:
                if ml is None: continue
                i = int(round(xs)) - ml["x0"]
                if not (0 <= i < len(ml["top"])): continue
                # a line in the stack: its core within the stack window beside the stem (either side, 0.6 sp out)
                for dx in (-int(0.6 * sp), int(0.6 * sp)):
                    j = min(max(i + dx, 0), len(ml["top"]) - 1)
                    if lo <= ml["top"][j] and ml["bot"][j] <= hi: online = True
            state = "narrowed" if v["state"] != "read" else "read"
            why = (v.get("why") or "").split(",")[0] or "-"
            out[(online, state)] += 1
            out[(online, state, why)] += 1
            if online and state == "narrowed" and why == "open": ex[pl + str(p)].append([int(xs), int(tip), end, v["certain"], v["possible"], r["subject"]])
    print(pl, p)
    for on in (True, False):
        n = out[(on, "read")] + out[(on, "narrowed")]
        print("   line in the stack" if on else "   no line in stack", "ends", n, "narrowed", out[(on, "narrowed")], "(%.1f%%)" % (100 * out[(on, 'narrowed')] / max(1, n)),
              {k[2]: v for k, v in out.items() if len(k) == 3 and k[0] == on and k[1] == "narrowed"})
    json.dump(ex, open(D + f"tips_open_{pl}_{p}.json", "w"))
