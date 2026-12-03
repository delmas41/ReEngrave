"""ROADMAP 2.383 r2 -- read the lane_report's per-arm symbol files and say, for each of Sean's 24-tile-sheet boxes (2026-12-02, `out/print/not-notes-2384/`), whether a NOTE is written
over it in each arm (matched by PLACE: a written note whose page box overlaps the tile's box). Tiles 6, 11, 14 are "part of an F" (must stop being notes with the flag ON); the twelve
real notes (4, 7, 8, 9, 12, 15, 16, 17, 18, 20, 21, 24) must stay notes. Usage: r2_tiles_check.py WORKDIR  (the lane_report's work dir; prints plain lines, no tables)."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
KEY = ROOT / "out" / "print" / "not-notes-2384" / "tiles_24_key.json"
PIECES = {6, 11, 14}
REAL = {4, 7, 8, 9, 12, 15, 16, 17, 18, 20, 21, 24}


def _overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    return w * h / float(min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])) or 1.0)


def main(work):
    work = pathlib.Path(work)
    key = json.load(open(KEY))
    syms, pages = {}, {}
    for plate in ("litolff", "brahms"):
        for arm in ("off", "on"):
            f = work / ("%s.%s.symbols.json" % (plate, arm))
            if f.exists():
                d = json.load(open(f))
                syms[(plate, arm)] = d.get("hosts") or []
                pages[(plate, arm)] = set((d.get("fingerprint") or {}).get("pages") or ())
    bad = 0
    for t in key:
        n, plate, page, box = t["tile"], t["plate"], t["page"], t["box_page_px"]
        got = {}
        for arm in ("off", "on"):
            hs = syms.get((plate, arm))
            if hs is None or page not in pages.get((plate, arm), ()):
                got[arm] = "not read"
                continue
            hit = [h for h in hs if h.get("page") == page and h.get("kind") == "note" and h.get("box") and _overlap(box, h["box"]) >= 0.3]
            got[arm] = "note written" if hit else "no note"
        want = "piece of an F: must be no note ON" if n in PIECES else ("real note: must stay a note ON" if n in REAL else "not a note or a rest (not asked of this lane)")
        flag = ""
        if n in PIECES and got["on"] == "note written":
            flag = "  <-- STILL A NOTE"
        if n in REAL and got["off"] == "note written" and got["on"] == "no note":
            flag = "  <-- REAL NOTE LOST"
            bad += 1
        if got["off"] == "not read" and got["on"] == "not read":
            continue
        print("tile %2d %-8s p%-2d OFF %-13s ON %-13s (%s)%s" % (n, plate, page, got["off"], got["on"], want, flag))
    print("real notes lost: %d (must be 0)" % bad)


if __name__ == "__main__":
    main(sys.argv[1])
