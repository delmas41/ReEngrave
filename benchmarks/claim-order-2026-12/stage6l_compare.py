"""ROADMAP 2.378 stage 6l: compare the two arms (OMR_BARLINE_CLAIM_FIRST unset = OFF, =1 = ON) of the whole-page proof in DIR, for each of `b8` (Brahms page 8) and `l2` (Litolff
page 2): the exported MusicXML byte for byte; what the written file gained / lost by kind, by place (`lane_report.parse_symbols` + `diff_arms`, the one shared diff); the colour marks
(red = unread, blue = guessed) counted in each file; whether the quarter rest `glyph/8/1/5/9/3` (Brahms p8, system 1, staff 5, bar 9) is written in each arm; and Sean's judged answers
(`judged.score`, by place) OFF against ON: right->wrong must be 0. A step that cannot run is said NOT RUN, never read as agreement.

    python3 benchmarks/claim-order-2026-12/stage6l_compare.py DIR
"""
from __future__ import annotations

import collections
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
D = pathlib.Path(sys.argv[1])
PAGES = {"b8": ("brahms", 8, 32.0), "l2": ("litolff", 2, 15.75)}
REST = "glyph/8/1/5/9/3"


def main() -> None:
    from tools.omr.staged import judged as J
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import claim_order_bench as B
    idx = json.loads(J.INDEX_PATH.read_text())
    for tag, (doc, page, unit) in PAGES.items():
        print("== %s: %s page %d ==" % (tag, doc, page))
        have = {a: (D / ("%s.%s.record.json" % (tag, a))).exists() and (D / ("%s.%s.musicxml" % (tag, a))).exists() for a in ("off", "on")}
        if not all(have.values()):
            print("  NOT RUN: arm files missing %s" % have)
            continue
        xml, boxes = {}, {}
        for a in ("off", "on"):
            xml[a] = (D / ("%s.%s.musicxml" % (tag, a))).read_text()
            rec = json.loads((D / ("%s.%s.record.json" % (tag, a))).read_text())["record"]
            boxes[a] = {k: v for k, v in LR.glyph_boxes(rec["observations"]).items() if v["page"] == page}
        same = xml["off"] == xml["on"]
        print("  musicxml: OFF %d bytes sha %s | ON %d bytes sha %s | %s" % (len(xml["off"]), hashlib.sha256(xml["off"].encode()).hexdigest()[:12],
                                                                         len(xml["on"]), hashlib.sha256(xml["on"].encode()).hexdigest()[:12], "BYTE-IDENTICAL" if same else "DIFFERENT"))
        ch = B.written_changes(xml["off"], boxes["off"], xml["on"], boxes["on"], unit)
        print("  written-file changes OFF -> ON: %s" % ch["line"])
        for r in ch["changes"][:40]:
            print("    %-8s %-6s %s %s %s" % (r["side"], r["kind"], r["place"], r["rg"], r["value"]))
        for a in ("off", "on"):
            cols = collections.Counter(re.findall(r'color="(#[0-9A-Fa-f]{6})"', xml[a]))
            print("  colour marks, %s arm: %s" % (a.upper(), dict(cols)))
        if tag == "b8":
            for a in ("off", "on"):
                syms = LR.parse_symbols(xml[a], boxes[a])
                hit = [h for h in syms["hosts"] if REST in json.dumps(h, default=str)]
                print("  %s written in %s arm: %s" % (REST, a.upper(), ("YES " + json.dumps(hit[0], default=str)[:200]) if hit else "NO"))
        try:
            sc = {a: J.score(idx, D / ("%s.%s.record.json" % (tag, a)), doc) for a in ("off", "on")}
            moves = J.compare_scores(sc["off"], sc["on"])
            rw = [m for m in moves if m["a"] == "right" and m["b"] == "wrong"]
            print("  judged (%s): OFF totals %s | ON totals %s" % (doc, sc["off"]["totals"], sc["on"]["totals"]))
            print("  judged answers that moved: %d; right->wrong: %d %s" % (len(moves), len(rw), "" if not rw else rw))
            for m in moves:
                print("    ", m)
        except Exception as e:                                      # noqa: BLE001
            print("  judged: NOT RUN (%s: %s)" % (type(e).__name__, str(e)[:300]))


if __name__ == "__main__":
    main()
