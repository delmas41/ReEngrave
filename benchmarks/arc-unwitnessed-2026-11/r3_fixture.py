"""ROADMAP 2.369 r3 -- pack `r3_capture.py`'s binder inputs for Sean's six `unread_ink_at_end` tiles into the test fixture
`tools/omr/tests/data/arc_own_end_2_369r3.json.gz`. Reading only.

    python3 benchmarks/arc-unwitnessed-2026-11/r3_fixture.py CAPTURE_DIR
"""
import gzip
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = [("b8.json", "brahms", 3, "slur", None), ("b15.json", "brahms", 8, "tie", None), ("b16.json", "brahms", 13, "slur", None),
        ("b6.json", "brahms", 24, "slur", None), ("l5.json", "litolff", 5, "tie", [831.0, 987.0]), ("l5.json", "litolff", 23, "tie", [1158.0, 1251.0])]
KEEP = ("d", "heads", "usable", "end_pitch", "alt", "unread", "others", "ink_ends", "sp", "answer")


def main(cap: pathlib.Path) -> None:
    out = []
    for f, plate, tile, kind, corner in SPEC:
        caps = json.loads((cap / f).read_text())
        if corner:
            caps = [c for c in caps if c["corner"] == corner]
        c = next((c for c in caps if "unread_ink_at_end" in json.dumps(c["answer"])), caps[0])          # the call at the tile's own staff (a far-side re-bind calls twice)
        print(f, tile, len(caps), c["ink_ends"], json.dumps(c["answer"].get("left"))[:110], "|", json.dumps(c["answer"].get("right"))[:110])
        out.append(dict(plate=plate, tile=tile, sean=kind, sheet="out/print/arc-ledger/not_witnessed_%s_24.png" % plate, **{k: c[k] for k in KEEP}))
    p = ROOT / "tools/omr/tests/data/arc_own_end_2_369r3.json.gz"
    p.write_bytes(gzip.compress(json.dumps(out).encode()))
    print(p, p.stat().st_size)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
