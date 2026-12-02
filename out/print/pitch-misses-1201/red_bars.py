"""Which bars turned red / stopped being red between the OFF and ON exported files of a lane_report arm pair, in buckets.
usage: python3 red_bars.py PLATE_OFF.musicxml PLATE_ON.musicxml
status of a bar (part id, measure number): RED = a red `does not add up` words; UNREAD = other red words / gaps (marked unread, not red); CLEAN."""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

RED = "#D00000"


def bars(path):
    root = ET.parse(path).getroot()
    out = {}
    for part in root.iter("part"):
        pid = part.get("id")
        for m in part.findall("measure"):
            words = [(w.text or "").strip() for w in m.iter("words") if w.get("color") == RED]
            brackets = [b for b in m.iter("bracket") if b.get("color") == RED]
            red = any(w.startswith("does not add up") for w in words)
            other = [w for w in words if not w.startswith("does not add up")] + (["bracket"] if brackets and not red else [])
            notes = []
            for n in m.findall("note"):
                p = n.find("pitch")
                pit = None
                if p is not None:
                    pit = "%s%s%s" % (p.findtext("step"), {"1": "#", "-1": "b", "0": ""}.get(p.findtext("alter") or "0", "?"), p.findtext("octave"))
                notes.append((n.get("rg"), "rest" if n.find("rest") is not None else pit, n.findtext("type"), len(n.findall("dot")), n.get("color")))
            status = "RED" if red else ("UNREAD" if other else "CLEAN")
            out[(pid, m.get("number"))] = dict(status=status, words=words, notes=notes)
    return out


def main(off_path, on_path):
    a, b = bars(off_path), bars(on_path)
    print("bars OFF %d ON %d; red OFF %d ON %d" % (len(a), len(b), sum(v["status"] == "RED" for v in a.values()), sum(v["status"] == "RED" for v in b.values())))
    turned = Counter()
    stopped = Counter()
    detail = []
    for k in sorted(set(a) | set(b), key=lambda t: (t[0], int(t[1]) if t[1].isdigit() else 0)):
        sa = a.get(k, {}).get("status")
        sb = b.get(k, {}).get("status")
        if sb == "RED" and sa != "RED":
            bucket = {"UNREAD": "a_was_unread", "CLEAN": "b_added_up_before"}.get(sa, "c_other_absent_in_off")
            turned[bucket] += 1
            detail.append((bucket, k, a.get(k), b.get(k)))
        if sa == "RED" and sb != "RED":
            stopped["now_" + str(sb)] += 1
            detail.append(("stopped_" + str(sb), k, a.get(k), b.get(k)))
    print("turned red:", dict(turned), " stopped being red:", dict(stopped))
    for bucket, k, x, y in detail:
        if bucket.startswith("b_") or bucket.startswith("c_"):
            nx = {n[0]: n[1:] for n in (x or {}).get("notes", []) if n[0]}
            ny = {n[0]: n[1:] for n in (y or {}).get("notes", []) if n[0]}
            ch = [(g, nx.get(g), ny.get(g)) for g in sorted(set(nx) | set(ny)) if nx.get(g) != ny.get(g)]
            print(bucket, k, "words ON", (y or {}).get("words"), "changed notes:", ch[:6])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
