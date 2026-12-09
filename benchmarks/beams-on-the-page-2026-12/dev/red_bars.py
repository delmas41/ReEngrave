"""2.402: which bars are red in one arm's MusicXML and not the other's (a bar holding any element coloured red)."""
import sys, re
import xml.etree.ElementTree as ET


def red(p):
    out = set()
    root = ET.parse(p).getroot()
    for part in root.iter("part"):
        for m in part.iter("measure"):
            for e in m.iter():
                c = (e.get("color") or "").upper()
                if c.startswith("#") and len(c) >= 7 and int(c[1:3], 16) > 0xC0 and int(c[3:5], 16) < 0x60 and int(c[5:7], 16) < 0x60:
                    out.add((part.get("id"), m.get("number")))
                    break
    return out


a, b = red(sys.argv[1]), red(sys.argv[2])
print("red OFF", len(a), "ON", len(b))
print("only OFF:", sorted(a - b))
print("only ON:", sorted(b - a))
