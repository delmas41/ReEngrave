"""2.467 Part B: every natural the bar-truth session's filled page names (a LEAD, never truth), followed through the
STAGED record: the detector box near the head (class, score), ADJUDICATE (is-an-accidental, owner, the note's
accidental verdict), and what the exported file writes. Read only; no gather, no adjudicate.

  PYTHONPATH=. python3 benchmarks/brahms-pitch-moved-2026-12/naturals.py SLICE_DIR SYMBOLS.json FILLED.txt PAGE FILLPY [--all] > out.json
--all: every accidental in force against the key (sharps and flats too), not only naturals.
FILLPY: a read-only copy of benchmarks/bar-truth-2026-12/fill.py from origin/claude/bar-truth-2448-e2cf67 (its parser)."""
import json, re, sys, importlib.util
from fractions import Fraction

sl, symf, filled, page, fillpy = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
ALL = "--all" in sys.argv
spec = importlib.util.spec_from_file_location("btfill", fillpy); F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
PFX = "glyph/%d/" % page
KEY_FLATS = "BEADGCF"; KEY_SHARPS = "FCGDAEB"

lines, boxes, cls, keys = {}, {}, {}, {}
for l in open(sl + "/observations.jsonl"):
    if PFX not in l and ('"staff/%d/' % page) not in l:
        continue
    o = json.loads(l)
    q, s = o["quantity"], o["subject"]
    if q == "staff_lines" and s.startswith("staff/%d/" % page):
        lines[s] = o["value"]
    elif q == "glyph_box" and s.startswith(PFX):
        d = o["detail"]
        boxes[s] = d["bbox_page_px"]; cls[s] = (o["value"][0], round(o["score"] or 0, 3), d.get("category"))
V = {}
for l in open(sl + "/verdicts.jsonl"):
    if PFX not in l and ('"staff/%d/' % page) not in l:
        continue
    v = json.loads(l)
    if v["quantity"] in ("accidental", "accidental_owner", "accidental_is_not_an_accidental", "pitch", "key_signature", "clef"):
        V[(v["subject"], v["quantity"])] = v
sym = json.load(open(symf))
hosts = [h for h in sym["hosts"] if h["page"] == page and h["kind"] == "note"]


def parse_pitch(p):
    m = re.match(r"([A-G])(-?\d*?)(\d)$", p)
    return m.group(1), int(m.group(2) or 0), int(m.group(3))


def key_alter(fifths, step):
    if fifths < 0 and step in KEY_FLATS[:-fifths]:
        return -1
    if fifths > 0 and step in KEY_SHARPS[:fifths]:
        return 1
    return 0


bars = F.parse_file(filled)
out = []
for (staff, bar), b in sorted(bars.items()):
    if b["events"].strip() in ("R", ""):
        continue
    try:
        voices = F.parse_bar(b["events"])
    except Exception as e:
        continue
    # the filled file's staff index is the staff's place in ITS system (a system may lack a staff): match on the
    # host's own (system, staff) place, never on a part number
    cands = [h for h in hosts if h["rg"] and h["rg"].split("/")[3] == str(staff) and h["measure"] == str(bar)]
    if not cands:
        continue
    sysno = cands[0]["rg"].split("/")[2]
    kv = V.get(("staff/%d/%s/%d" % (page, sysno, staff), "key_signature"))
    fifths = kv["value"] if kv and kv["outcome"] == "decided" else None
    for vi, ev_list in enumerate(voices):
        t = Fraction(0)
        for ev in ev_list:
            dur = ev.get("q") or ev.get("dur_q") or 0
            for p in ev.get("pitches", []):
                step, octv, alt, printed_n = p if isinstance(p, tuple) else (p["step"], p["octave"], p["alter"], p.get("natural"))
                ka = key_alter(fifths or 0, step)
                natural_vs_key = (alt == 0 and ka != 0)
                against_key = alt != ka                      # --all: every accidental in force (naturals AND sharps/flats)
                if not (printed_n or natural_vs_key or (ALL and against_key)):
                    continue
                same = [h for h in cands if parse_pitch(h["pitch"])[0] == step and parse_pitch(h["pitch"])[2] == octv] if True else []
                same = [h for h in cands if h["pitch"] and parse_pitch(h["pitch"])[0] == step and parse_pitch(h["pitch"])[2] == octv]
                same.sort(key=lambda h: abs(float(Fraction(h["onset"])) - float(t)))
                h = same[0] if same else None
                row = dict(staff=staff, bar=bar, voice=vi, onset=str(t), step=step, octave=octv, truth_alter=alt,
                           printed_natural=bool(printed_n), key=fifths)
                if h:
                    s, a, o_ = parse_pitch(h["pitch"])
                    row.update(written=h["pitch"], written_alter=a, written_acc=h["sub"].get("accidental"), blue=h["blue"],
                               rg=h["rg"], head_box=h["box"], ok=(a == alt))
                    nv = V.get((h["rg"], "accidental"))
                    row["note_acc_verdict"] = (nv["value"], nv["decider"], nv["reason"], (nv.get("detail") or {}).get("accidental_glyph")) if nv else None
                    # accidental glyphs just left of the head on its staff
                    hx0, hy0, hx1, hy1 = h["box"]; hc = (hy0 + hy1) / 2
                    st = "staff/%d/%s/%s" % (page, *h["rg"].split("/")[2:4])
                    L = lines.get(st); sp = (L[-1] - L[0]) / 4 if L else 30
                    near = []
                    for g, bb in boxes.items():
                        c = cls[g]
                        if c[2] != "accidental" or not g.startswith("glyph/%d/%s/%s/" % (page, *h["rg"].split("/")[2:4])):
                            continue
                        gx0, gy0, gx1, gy1 = bb
                        if gx1 <= hx0 + 0.3 * sp and gx0 >= hx0 - 4.0 * sp and gy0 - 0.8 * sp <= hc <= gy1 + 0.3 * sp:
                            acc_v = V.get((g, "accidental_is_not_an_accidental")); own = V.get((g, "accidental_owner"))
                            near.append(dict(g=g, cls=c[0], score=c[1], box=[round(x) for x in bb],
                                             not_acc=(acc_v["value"], acc_v["reason"]) if acc_v else None,
                                             owner=(own["outcome"], own["value"], own["reason"]) if own else None))
                    row["near_accidentals"] = sorted(near, key=lambda n: -n["box"][2])
                else:
                    row.update(written=None, ok=None)
                out.append(row)
            t += Fraction(dur).limit_denominator(64) if dur else 0
json.dump(out, sys.stdout, indent=0, default=str)
