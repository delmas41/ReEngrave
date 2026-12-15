"""2.528 checks: what each arm writes in a bar. usage: bar_dump.py OFF.xml ON.xml page/system/staff/cell ...
A bar is found by the rg stamps 'glyph/page/system/staff/cell/*' on its notes/rests."""
import sys, re
import xml.etree.ElementTree as ET
def measures(path):
    t = ET.parse(path).getroot(); out = []
    for pi, part in enumerate(t.findall("part")):
        for m in part.findall("measure"):
            out.append((part.get("id"), m.get("number"), m))
    return out
def describe(m):
    div = None; rows = []; voices = {}
    for n in m.iter("note"):
        v = n.findtext("voice") or "1"; d = int(n.findtext("duration") or 0)
        kind = "rest" if n.find("rest") is not None else (n.findtext("pitch/step", "?") + n.findtext("pitch/octave", "") if n.find("pitch") is not None else "?")
        if n.find("chord") is None: voices[v] = voices.get(v, 0) + d
        rows.append(f"v{v} {kind}:{n.findtext('type','')}:{d}{'' if n.get('print-object')!='no' else '(hidden)'}{' blue' if n.get('color') else ''}")
    for dv in m.iter("divisions"): div = int(dv.text)
    words = [w.text for w in m.iter("words") if w.text]
    return rows, voices, words
def find(ms, prefix):
    hits = []
    for pid, num, m in ms:
        if any((n.get("rg") or "").startswith(prefix) for n in m.iter("note")): hits.append((pid, num, m))
    return hits
if __name__ == "__main__":
    off, on = measures(sys.argv[1]), measures(sys.argv[2])
    for key in sys.argv[3:]:
        pre = "glyph/" + key + "/"
        for arm, ms in (("OFF", off), ("ON ", on)):
            for pid, num, m in find(ms, pre):
                rows, voices, words = describe(m)
                print(f"{key} {arm} {pid} m{num} voice-sums(divs)={voices} | {' ; '.join(rows)} | words={words}")
