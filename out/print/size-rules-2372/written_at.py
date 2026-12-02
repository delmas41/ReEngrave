"""2.372 r2: is a glyph WRITTEN in an exported page file? python3 written_at.py DIR PAGE glyph [glyph...]
Prints, for each arm (off/on), the <note> stamped rg="glyph" (pitch, type, chord/rest) or 'not written'."""
import re
import sys
import xml.etree.ElementTree as ET

d, page, glyphs = sys.argv[1], sys.argv[2], sys.argv[3:]
for arm in ("off", "on"):
    try:
        root = ET.fromstring(open("%s/p%s.%s.musicxml" % (d, page, arm)).read())
    except OSError:
        continue
    notes = {}
    for part in root.iter("part"):
        for m in part.findall("measure"):
            for n in m.findall("note"):
                notes[n.get("rg")] = (part.get("id"), m.get("number"), n)
    for g in glyphs:
        if g not in notes:
            print(arm, g, "NOT WRITTEN")
            continue
        pid, mn, n = notes[g]
        p = n.find("pitch")
        pitch = "%s%s%s" % (p.findtext("step"), p.findtext("octave"), "#" if p.findtext("alter") == "1" else "") if p is not None else "rest" if n.find("rest") is not None else "?"
        print(arm, g, "part", pid, "bar", mn, pitch, n.findtext("type"), "chord" if n.find("chord") is not None else "", "color=" + (n.get("color") or ""), "dur", n.findtext("duration"), "voice", n.findtext("voice"))
