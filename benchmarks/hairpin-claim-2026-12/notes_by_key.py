"""ROADMAP 2.369 r5b -- notes gained / lost between two key-stamped MusicXML files (`page_from_record.py` output), matched by glyph key (`rg`), with pitch and
the arcs each carries, so a change in the file is named by place.

    python3 benchmarks/hairpin-claim-2026-12/notes_by_key.py OFF.musicxml ON.musicxml
"""
import sys
import xml.etree.ElementTree as ET


def read(path):
    out = {}
    root = ET.parse(path).getroot()
    for part in root.iter("part"):
        for m in part.findall("measure"):
            for n in m.findall("note"):
                p = n.find("pitch")
                ps = "rest" if n.find("rest") is not None else (p.findtext("step") + (p.findtext("alter") or "") + p.findtext("octave") if p is not None else "?")
                arcs = [("slur", s.get("type")) for s in n.iter("slur")] + [("tie", t.get("type")) for t in n.findall("tie")]
                out.setdefault(n.get("rg"), []).append((part.get("id"), m.get("number"), ps, n.findtext("type"), tuple(sorted(arcs))))
    return out


if __name__ == "__main__":
    a, b = read(sys.argv[1]), read(sys.argv[2])
    for k in sorted(set(a) - set(b), key=str):
        print("LOST  ", k, a[k])
    for k in sorted(set(b) - set(a), key=str):
        print("GAINED", k, b[k])
    for k in sorted(set(a) & set(b), key=str):
        if a[k] != b[k]:
            print("CHANGED", k, a[k], "->", b[k])
