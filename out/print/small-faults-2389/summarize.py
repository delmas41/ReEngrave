"""ROADMAP 2.389 queued measure: per page, marks gained/lost by kind between the OFF and ON exported MusicXML, plus the judged right->wrong line.
usage: summarize.py WORKDIR  (reads WORKDIR/<plate>_p<N>.<arm>.musicxml and .judged.txt) -> prints the summary."""
import collections
import pathlib
import re
import sys

KINDS = {"notes": r"<note[ >](?:(?!</note>).)*?<pitch>", "rests": r"<rest[ />]", "accidentals": r"<accidental[ >]", "ties": r"<tie ", "slurs": r"<slur ",
         "tremolos": r"<tremolo", "dots": r"<dot/>", "blue marks": r'color="#1F6FEB"', "red marks": r'color="#(?:FF0000|D[0-9A-F]{5})"'}


def counts(path):
    s = pathlib.Path(path).read_text(errors="replace")
    return {k: len(re.findall(p, s, re.S)) for k, p in KINDS.items()}


def main(work):
    work = pathlib.Path(work)
    pages = sorted({p.name.split(".")[0] for p in work.glob("*.off.musicxml")})
    for pg in pages:
        off, on = counts(work / f"{pg}.off.musicxml"), counts(work / f"{pg}.on.musicxml")
        diff = {k: on[k] - off[k] for k in KINDS if on[k] != off[k]}
        print(f"{pg}: OFF {off}")
        print(f"{pg}: changed ON-OFF {diff or 'NOTHING CHANGED (by count)'}")
        for arm in ("off", "on"):
            j = work / f"{pg}.{arm}.judged.txt"
            print(f"{pg}: judged {arm}: " + (" | ".join(l.strip() for l in j.read_text().splitlines()[-6:]) if j.exists() else "missing"))


if __name__ == "__main__":
    main(sys.argv[1])
