"""2.511 round 2 trace. No read. Saved ON/OFF records of the clean one-third and October Litolff arms + Sean's bar truth (read only)."""
import importlib.util, json, sys, re, collections, statistics
import xml.etree.ElementTree as ET
SP = "/private/tmp/claude-501/s/939606582134/scratchpad/r2511"
spec = importlib.util.spec_from_file_location("bt", SP + "/fake/tools/omr/staged/bar_truth.py")
bt = importlib.util.module_from_spec(spec); sys.modules["bt"] = bt; spec.loader.exec_module(bt)

TRUTH = bt.load_truth("litolff")
# 77 stacked chords: (page, system, staff, bar) -> set of printed pitch names
C77 = {}
for i, line in enumerate(open(SP + "/chords77.tsv")):
    if i == 0:
        continue
    f = line.rstrip("\n").split("\t")
    C77[(int(f[0]), int(f[1]), int(f[2]), str(f[3]))] = [x.replace("n", "") for x in f[5].split()]

def letter(nm):  # 'Bb4' -> 'B4'
    m = re.fullmatch(r"([A-G])(bb|b|#|x)?(-?\d+)", nm)
    return m.group(1) + m.group(3) if m else nm

def truth_heads():
    """{(page, system, staff, cell): {bar, name, heads:[dict(t, name, q, chord:[names], stacked, role)]}}"""
    out = {}
    for (pl_, page), bars in TRUTH.items():
        if page not in (2, 3):
            continue
        for b in bars:
            pl = b["place"]
            key = (page, pl["system"], pl["staff"], pl["cell"])
            voices = bt.parse_bar(b["events"])
            heads = []
            c77 = C77.get((page, pl["system"], pl["staff"], str(pl["bar"])))
            for v in voices:
                for t, e in zip(bt.onsets(v), v):
                    if e["rest"]:
                        continue
                    names = [bt.pname(p["step"], p["octave"], p["alter"]) for p in e["pitches"]]
                    for nm in names:
                        stacked = bool(c77) and nm in c77 and len(names) >= 2
                        role = None
                        if stacked:
                            # stacked pair: lower / upper by pitch order among the printed pair
                            def val(n):
                                m = re.fullmatch(r"([A-G])(bb|b|#|x)?(-?\d+)", n)
                                return int(m.group(3)) * 7 + "CDEFGAB".index(m.group(1))
                            srt = sorted(c77, key=val)
                            role = "lower" if nm == srt[0] else "upper" if nm == srt[-1] else "mid"
                        heads.append(dict(t=round(t, 4), name=nm, q=e["dur_q"], chord=names, stacked=stacked, role=role, bar=b["place"]["bar"],
                                          staff_name=pl.get("staff_name")))
            out[key] = dict(bar=b["place"]["bar"], staff_name=pl.get("staff_name"), heads=heads)
    return out

TH = truth_heads()

def written_notes(xml):
    """{rg: dict(name, type, dots, t, flag, bar_no)} and {(cell): [notes]}"""
    root = ET.fromstring(xml)
    by_rg, by_cell = {}, collections.defaultdict(list)
    for part in root.findall("part"):
        div = None
        for m in part.findall("measure"):
            d_ = m.find("attributes/divisions")
            if d_ is not None:
                div = int(d_.text)
            tv = collections.defaultdict(float); last = {}
            for el in m:
                if el.tag == "forward":
                    v = el.findtext("voice") or "1"; tv[v] += float(el.findtext("duration") or 0) / (div or 1); continue
                if el.tag != "note":
                    continue
                v = el.findtext("voice") or "1"
                dur = float(el.findtext("duration") or 0) / (div or 1)
                chord = el.find("chord") is not None
                t = last.get(v, tv[v]) if chord else tv[v]
                if not chord:
                    last[v] = t; tv[v] += dur
                p = el.find("pitch")
                if p is None:
                    continue
                nm = bt.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0)))
                rg = el.get("rg"); c = bt.cell_of_rg(rg)
                rec = dict(rg=rg, name=nm, type=el.findtext("type"), dots=len(el.findall("dot")), t=round(t, 4), flag=bt.flag_of(el), measure=m.get("number"))
                if rg:
                    by_rg[rg] = rec
                if c:
                    by_cell[c].append(rec)
    return by_rg, by_cell

def load_arm(arm):
    W = SP + "/" + arm + "/work/"
    R = json.load(open(W + "litolff.on.gathered.record.json"))["record"]
    M = json.load(open(W + "litolff.on.mini-record.json"))
    obs = R["observations"]
    sh = [o for o in obs if o["quantity"] == "second_hollow" and o["subject"].split("/")[1] in "23"]
    ink = {}
    box = {}
    for o in obs:
        if o["quantity"] == "notehead_ink":
            ink[o["subject"]] = o
        elif o["quantity"] == "glyph_box":
            box[o["subject"]] = o
    ver = collections.defaultdict(list)
    for v in R["verdicts"]:
        ver[v["subject"]].append(v)
    on = written_notes(open(W + "litolff.on.musicxml").read())
    off = written_notes(open(W + "litolff.off.musicxml").read())
    return dict(sh=sh, ink=ink, box=box, ver=ver, on=on, off=off)

def last(vs, q):
    xs = [v for v in vs if v["quantity"] == q]
    return xs[-1] if xs else None

def centers(ink_o):
    d = (ink_o or {}).get("detail") or {}
    out = {}
    for k in ("ink_raw", "ink_net", "ink_off_line"):
        r = d.get(k)
        w = (r.get("windows") if isinstance(r, dict) else None) or {}
        out[k] = w.get("center")
    return out

def reading(cs):
    seen = [c for c in cs.values() if c is not None]
    if not seen:
        return "unread"
    return "light" if min(seen) <= 0.75 else "filled"

def cell_of(subject):
    p = subject.split("/")
    return tuple(int(x) for x in p[1:5])

def truth_match(arm, subject, wnote, vs):
    """The truth head this glyph is, by (cell, pitch letter) -- the written note's own pitch if written, else the decided pitch verdicts."""
    cell = cell_of(subject)
    tb = TH.get(cell)
    if not tb:
        return None, "no truth bar here", []
    names = []
    if wnote:
        names.append(wnote["name"])
    else:
        for v in vs:
            if v["quantity"] == "pitch" and v["outcome"] == "decided" and v["value"]:
                names.append(str(v["value"]))
    cands = []
    for h in tb["heads"]:
        for n in names:
            if letter(h["name"]) == letter(n):
                cands.append(h)
    if wnote:
        exact = [h for h in cands if abs(h["t"] - wnote["t"]) < 1e-6]
        if exact:
            return exact[0], "by pitch and beat", names
    if len(cands) == 1:
        return cands[0], "by pitch (one such head in the bar)", names
    if len(cands) > 1:
        return cands[0], "AMBIGUOUS %d heads of that pitch" % len(cands), names
    return None, "no truth head of that pitch in the bar", names

def written_right(side, cell, head):
    """Is there a written note at (cell, truth name incl. accidental, truth beat) in this file (side = by_cell)? returns 'right'/'wrong value'/'none'"""
    ns = side[1].get(cell, [])
    for n in ns:
        if n["name"] == head["name"] and abs(n["t"] - head["t"]) < 1e-6:
            q = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25}.get(n["type"], 0) * (1.5 if n["dots"] == 1 else 1)
            return "right" if abs(q - head["q"]) < 1e-6 else "pitch right, value %s" % n["type"], n
    # same letter at the beat = step/accidental off
    for n in ns:
        if abs(n["t"] - head["t"]) < 1e-6 and letter(n["name"]) == letter(head["name"]):
            return "accidental only (%s)" % n["name"], n
    for n in ns:
        if abs(n["t"] - head["t"]) < 1e-6 and abs(bt._STEP_I[n["name"][0]] + 7 * int(re.search(r"-?\d+$", n["name"]).group()) -
                                              bt._STEP_I[head["name"][0]] - 7 * int(re.search(r"-?\d+$", head["name"]).group())) == 1:
            return "a step off (%s)" % n["name"], n
    return "none", None

def per_box(arm):
    A = load_arm(arm)
    rows = []
    for o in sorted(A["sh"], key=lambda o: o["subject"]):
        s = o["subject"]; cell = cell_of(s)
        vs = A["ver"].get(s, [])
        dur = [v for v in vs if v["quantity"] == "duration"]
        first = next((v for v in dur if v["decider"] == "adjudicate_duration"), dur[0] if dur else None)
        fin = dur[-1] if dur else None
        wn_on = A["on"][0].get(s)
        head, how, names = truth_match(arm, s, wn_on, vs)
        cs = centers(A["ink"].get(s))
        real = head is not None and head["q"] >= 2.0
        row = dict(subject=s, relation=o["detail"]["relation"], second_class=o["value"], second_score=round(o["score"], 2),
                   prod_class=o["detail"].get("production_class"), iou=o["detail"].get("iou"),
                   adj_outcome=first["outcome"] if first else None, adj_reason=first["reason"] if first else None,
                   final_outcome=fin["outcome"] if fin else None, final_reason=fin["reason"] if fin else None,
                   final_value=(fin["value"] or {}).get("written") if fin and fin["outcome"] == "decided" and isinstance(fin["value"], dict) else None,
                   margin=(first or {}).get("detail", {}).get("hollow_margin") or ((first or {}).get("detail", {}).get("second_hollow") or {}).get("margin"),
                   interior=((first or {}).get("detail", {}).get("second_hollow") or {}).get("interior"),
                   centers=cs, ink_reading=reading(cs),
                   pitch_verdicts=[str(v["value"]) for v in vs if v["quantity"] == "pitch" and v["outcome"] == "decided"],
                   truth=("%s %s q=%s beat %s bar %s %s%s" % (head["name"], "stacked-" + head["role"] if head["stacked"] else "single/other", head["q"], head["t"], head["bar"], head["staff_name"], "" if how.startswith("by pitch and") else " [" + how + "]")) if head else how,
                   real_head=real, stacked=bool(head and head["stacked"]), role=head["role"] if head else None,
                   written_on=("%s %s %s %s" % (wn_on["name"], wn_on["type"], wn_on["flag"], "beat %s" % wn_on["t"])) if wn_on else "not written (no note carries this glyph)")
        if head:
            row["off_file"] = written_right(A["off"], cell, head)[0]
            row["on_file"] = written_right(A["on"], cell, head)[0]
        rows.append(row)
    return A, rows

if __name__ == "__main__":
    out = {}
    for arm in ("oct", "third2-litolff"):
        A, rows = per_box(arm)
        out[arm] = rows
    json.dump(out, open(SP + "/trace_boxes.json", "w"), indent=1)
    for arm, rows in out.items():
        print("==", arm, len(rows), collections.Counter(r["relation"] for r in rows))
        for rel in ("second_only", "disagrees", "agrees"):
            rr = [r for r in rows if r["relation"] == rel]
            print(" ", rel, len(rr), "real heads (truth half/whole at that pitch):", sum(r["real_head"] for r in rr), "stacked-chord members:", sum(r["stacked"] for r in rr))
            print("    adjudicate reasons:", dict(collections.Counter(r["adj_reason"] for r in rr)))
