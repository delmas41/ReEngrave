"""Sean's 24 pitch-sheet tiles against an exported MusicXML: step, alter, blue.
usage: python3 check_tiles.py XML [XML ...]   (each XML covers the pages it was made from; tiles on other pages are skipped)"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
MAN = HERE.parents[1] / "print" / "ledger-sheets" / "pitch_unread_clef_brahms_24.manifest.json"
# tile -> (step, alter or None when Sean did not name one). alter: 0 natural, 1 sharp, -1 flat.
SEAN = {1: ("G", None), 2: ("F", None), 3: ("B", 0), 4: ("D", 1), 5: ("A", None), 6: ("F", None), 7: ("C", None), 8: ("G", None),
        9: ("B", None), 10: ("D", 1), 11: ("F", None), 12: ("D", None), 13: ("B", 0), 14: ("F", None), 15: ("G", None), 16: ("G", None),
        17: ("D", 1), 18: ("D", 1), 19: ("B", 0), 20: ("B", 0), 21: ("A", -1), 22: ("D", None), 23: ("A", -1), 24: ("D", None)}


def notes(xml):
    out = {}
    for m in re.finditer(r'<note\b[^>]*\brg="([^"]+)"[^>]*>(.*?)</note>', xml, re.S):
        body = m.group(2)
        step = re.search(r"<step>(\w)</step>", body)
        alt = re.search(r"<alter>(-?\d+)</alter>", body)
        out.setdefault(m.group(1), (step.group(1) if step else None, int(alt.group(1)) if alt else 0, 'color="#1F6FEB"' in m.group(0)[:200]))
    return out


def main(paths):
    man = json.load(open(MAN))
    allnotes = {}
    for p in paths:
        allnotes.update(notes(open(p).read()))
    step_ok = alter_ok = alter_named = seen = 0
    rows = []
    for t in man["tiles"]:
        n = t["tile"]
        g = t["glyph"]
        want = SEAN[n]
        got = allnotes.get(g)
        if got is None:
            rows.append("%2d %-20s want %s%s  FILE: not written" % (n, g, want[0], want[1]))
            continue
        seen += 1
        s_ok = got[0] == want[0]
        a_ok = None if want[1] is None else got[1] == want[1]
        step_ok += s_ok
        if want[1] is not None:
            alter_named += 1
            alter_ok += bool(a_ok)
        rows.append("%2d %-20s want %s %-4s got %s alter %s blue %s  step %s alter %s" % (
            n, g, want[0], want[1], got[0], got[1], got[2], "ok" if s_ok else "MISS", "-" if a_ok is None else ("ok" if a_ok else "MISS")))
    print("\n".join(rows))
    print("tiles written %d of 24; step right %d; alter right %d of %d where Sean named one" % (seen, step_ok, alter_ok, alter_named))


if __name__ == "__main__":
    main(sys.argv[1:])
