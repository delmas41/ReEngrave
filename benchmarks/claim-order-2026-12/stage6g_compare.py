"""ROADMAP 2.378 stage 6g: compare the two arms of the Brahms p8 proof in DIR (`b8.off.*`, `b8.on.*`): the saved records row for row (every key; the record's run-time stamps set aside),
the exported MusicXML byte for byte, and what the ledger probe saw at the header and word steps. Prints a small summary; exit 0 either way."""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
SKIP = ("seconds", "elapsed", "timing", "timings", "wall", "started", "finished", "created", "time", "date", "run_at", "step_seconds", "duration_s", "gather_s", "peak_rss_gb", "rss_gb", "stage_s", "peak_rss_gb_after_stage", "wall_s", "ms")


def load(arm):
    return json.loads((D / ("b8.%s.record.json" % arm)).read_text())


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in SKIP and k != "env_overrides"}   # env_overrides names the flag under test: the one expected difference
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def walk(a, b, path, out):
    if len(out) >= 12:
        return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append("%s/%s only in %s" % (path, k, "ON" if k in b else "OFF"))
            else:
                walk(a[k], b[k], "%s/%s" % (path, k), out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append("%s length %d vs %d" % (path, len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, "%s[%d]" % (path, i), out)
    elif a != b:
        out.append("%s: %r vs %r" % (path, str(a)[:60], str(b)[:60]))


off, on = strip(load("off")), strip(load("on"))
diffs: list = []
walk(off, on, "", diffs)
print("records: top-level keys OFF %d ON %d" % (len(off), len(on)))
for k in ("observations", "abstentions", "verdicts"):
    print("  %-13s OFF %d ON %d" % (k, len(off["record"][k]), len(on["record"][k])))
print("record differences (time stamps set aside):", "NONE -- identical row for row" if not diffs else "")
for d in diffs:
    print("   ", d)
xo, xn = (D / "b8.off.musicxml").read_bytes(), (D / "b8.on.musicxml").read_bytes()
print("musicxml: OFF %d bytes sha %s | ON %d bytes sha %s | %s" % (len(xo), hashlib.sha256(xo).hexdigest()[:12], len(xn), hashlib.sha256(xn).hexdigest()[:12],
                                                                 "BYTE-IDENTICAL" if xo == xn else "DIFFERENT"))
for arm in ("off", "on"):
    p = D / ("probe.%s.json" % arm)
    if not p.exists():
        print("probe", arm, "missing")
        continue
    pr = json.loads(p.read_text())
    print("ledger probe, %s arm (OMR_GATHER_LEDGER_EARLY=%r):" % (arm.upper(), pr["early_flag"]))
    for step, snaps in pr["at"].items():
        s = snaps[0]
        print("   before %-24s steps filed: %s" % (step, s and s["steps"]))
        print("   %-31s first-holder strokes %s; rows %s" % ("", s and s["first_holder"], s and s["rows"]))
