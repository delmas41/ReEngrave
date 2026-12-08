"""ROADMAP 2.378 stage 6k: compare the two arms of the Brahms p8 proof in DIR (`b8.off.*`, `b8.on.*`; the ON arm has OMR_HAIRPIN_PAGE_INK=1): the saved records row for row
(every key; run-time stamps set aside), first as they are, then with the two new keys (`page_strokes`, `page_strokes_unlinked`) of the hairpin claim rows set aside -- what is
left is a change the flag made to something else; the exported MusicXML byte for byte; what the hairpin rows of the ON arm name (rows with page strokes, rows with none and
why, arm strokes unlinked, a page stroke filed by both rows of one hairpin); and what the ledger probe held before each step. Prints a small summary; exit 0 either way."""
from __future__ import annotations

import collections
import hashlib
import json
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
SKIP = ("seconds", "elapsed", "timing", "timings", "wall", "started", "finished", "created", "time", "date", "run_at", "step_seconds", "duration_s", "gather_s", "peak_rss_gb", "rss_gb", "stage_s", "peak_rss_gb_after_stage", "wall_s", "ms")
NEW = ("page_strokes", "page_strokes_unlinked")


def load(arm):
    return json.loads((D / ("b8.%s.record.json" % arm)).read_text())


def strip(o, new=False):
    if isinstance(o, dict):
        hairpin_claim = new and o.get("owner") == "hairpin" and o.get("unit") == "ink"
        return {k: strip(v, new) for k, v in o.items() if k not in SKIP and k != "env_overrides" and not (hairpin_claim and k in NEW)}   # env_overrides names the flag under test
    if isinstance(o, list):
        return [strip(v, new) for v in o]
    return o


def walk(a, b, path, out, cap=12):
    if len(out) >= cap:
        return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append("%s/%s only in %s" % (path, k, "ON" if k in b else "OFF"))
            else:
                walk(a[k], b[k], "%s/%s" % (path, k), out, cap)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append("%s length %d vs %d" % (path, len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, "%s[%d]" % (path, i), out, cap)
    elif a != b:
        out.append("%s: %r vs %r" % (path, str(a)[:60], str(b)[:60]))


raw_off, raw_on = load("off"), load("on")
print("records: observations OFF %d ON %d | abstentions OFF %d ON %d | verdicts OFF %d ON %d" % tuple(
    len(r["record"][k]) for k in ("observations", "abstentions", "verdicts") for r in (raw_off, raw_on)))
for label, new in (("as filed (time stamps set aside)", False), ("with the two new keys of the hairpin claim rows set aside", True)):
    diffs: list = []
    walk(strip(raw_off, new), strip(raw_on, new), "", diffs)
    print("record differences, %s:" % label, "NONE" if not diffs else "")
    for d in diffs:
        print("   ", d)
xo, xn = (D / "b8.off.musicxml").read_bytes(), (D / "b8.on.musicxml").read_bytes()
print("musicxml: OFF %d bytes sha %s | ON %d bytes sha %s | %s" % (len(xo), hashlib.sha256(xo).hexdigest()[:12], len(xn), hashlib.sha256(xn).hexdigest()[:12],
                                                                 "BYTE-IDENTICAL" if xo == xn else "DIFFERENT"))
for arm, rec in (("OFF", raw_off), ("ON", raw_on)):
    hp = [o for o in rec["record"]["observations"] if o["quantity"] == "claimed_area" and (o.get("detail") or {}).get("owner") == "hairpin"]
    with_ps = [o for o in hp if o["detail"].get("page_strokes")]
    empty = [o for o in hp if "page_strokes" in o["detail"] and not o["detail"]["page_strokes"]]
    unl = [o for o in hp if o["detail"].get("page_strokes_unlinked")]
    per = collections.defaultdict(list)
    for o in hp:
        for i in o["detail"].get("page_strokes") or ():
            per[(o["detail"]["owner_row"], i)].append(o["id"])
    print("%s arm hairpin claim rows %d (hairpins %d): with page strokes %d | field present but empty %d | arm strokes with no link %d (in %d rows) | page strokes named %d"
          % (arm, len(hp), len({o["detail"]["owner_row"] for o in hp}), len(with_ps), len(empty), sum(len(o["detail"]["page_strokes_unlinked"]) for o in unl), len(unl),
             sum(len(o["detail"]["page_strokes"]) for o in with_ps)))
    if arm == "ON":
        print("   (hairpin, page stroke) pairs %d; named by both rows of the one hairpin: %d; distinct page strokes %d"
              % (len(per), sum(1 for v in per.values() if len(set(v)) > 1), len({k[1] for k in per})))
        for o in empty + unl:
            print("   row", o["id"], o["subject"], "page_strokes", o["detail"].get("page_strokes"), "unlinked", o["detail"].get("page_strokes_unlinked"))
for arm in ("off", "on"):
    p = D / ("probe.%s.json" % arm)
    if not p.exists():
        print("probe", arm, "missing")
        continue
    pr = json.loads(p.read_text())
    print("ledger probe, %s arm (OMR_HAIRPIN_PAGE_INK=%r, OMR_GATHER_LEDGER_EARLY=%r):" % (arm.upper(), pr["early_flag"], pr.get("ledger_early")))
    for step, snaps in pr["at"].items():
        s = snaps[0]
        print("   before %-24s steps filed: %s" % (step, s and s["steps"]))
        print("   %-31s first-holder strokes %s; held by two or more %s; rows %s; unplaced rows %s" % ("", s and s["first_holder"], s and s["held_by_two_or_more"], s and s["rows"], s and s["unplaced_rows"]))
