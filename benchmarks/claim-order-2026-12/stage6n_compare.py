"""ROADMAP 2.378 stage 6n: compare the two arms (OMR_HAIRPIN_STAFF_ABOVE unset = OFF, =1 = ON) of the whole-page proof in DIR, for each of `b8` (Brahms page 8) and `l2` (Litolff page 2):
the exported MusicXML byte for byte; what the written file gained / lost by kind, by place (the one shared diff); the colour marks (red = unread, blue = guessed); Sean's judged answers
(`judged.score`, by place) OFF against ON: right->wrong must be 0; and the hairpin claim rows of each record: hairpins, rows, distinct page strokes NAMED (the `page_strokes` field),
page strokes named by more than one row (must be 0 ON), and, for the OFF arm and as information, the page strokes the rows' cell strokes REACH through the `Q.STROKE` link (the
per-staff rows stay, so that count stays). A step that cannot run is said NOT RUN, never read as agreement.

    python3 benchmarks/claim-order-2026-12/stage6n_compare.py DIR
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
PAGES = {"b8": ("brahms", 8, 32.0)}
BASE = 375000


def hairpin_stats(obs) -> dict:
    """Counts over the hairpin claim rows (`owner` hairpin) of a record's observations."""
    st = {r["subject"]: r for r in obs if r["quantity"] == "stroke"}
    hp = [r for r in obs if r["quantity"] == "claimed_area" and (r.get("detail") or {}).get("owner") == "hairpin"]
    named, reach = collections.defaultdict(set), collections.defaultdict(set)
    for r in hp:
        d = r["detail"]
        for i in d.get("page_strokes") or ():
            named[(d.get("owner_row"), i)].add(r["id"])
        _, p, s_, t = r["subject"].split("/")
        for cell, o in r["value"]:
            ln = (st.get("glyph/%s/%s/%s/%s/%d" % (p, s_, t, cell, BASE + o)) or {}).get("detail", {}).get("page_stroke")
            if ln:
                reach[(d.get("owner_row"), ln[0])].add(r["id"])
    per = collections.Counter(collections.Counter(r["detail"].get("owner_row") for r in hp).values())
    return {"hairpins": len({r["detail"].get("owner_row") for r in hp}), "rows": len(hp), "rows_per_hairpin": dict(per),
            "rows_with_page_strokes_field": sum(1 for r in hp if "page_strokes" in r["detail"]),
            "rows_with_also": sum(1 for r in hp if "also" in r["detail"]), "rows_with_named_on": sum(1 for r in hp if "page_strokes_named_on" in r["detail"]),
            "distinct_page_strokes_named": len({k[1] for k in named}), "named_by_more_than_one_row": sum(1 for v in named.values() if len(v) > 1),
            "distinct_page_strokes_reached_by_cell_links": len({k[1] for k in reach}), "reached_from_more_than_one_row": sum(1 for v in reach.values() if len(v) > 1)}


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
        print("  <wedge> elements in the file: OFF %d | ON %d" % (xml["off"].count("<wedge "), xml["on"].count("<wedge ")))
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
        for a in ("off", "on"):
            obs = json.loads((D / ("%s.%s.record.json" % (tag, a))).read_text())["record"]["observations"]
            print("  hairpin rows, %s arm: %s" % (a.upper(), json.dumps(hairpin_stats([o for o in obs if str(o["subject"]).split("/")[1:2] == [str(page)]]))))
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
