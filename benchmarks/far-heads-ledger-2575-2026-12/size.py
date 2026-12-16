"""ROADMAP 2.575 step 4: size on the movements from the WRITTEN files only (no record load). Blue `far_head_ledger_unread` notes by part and by page, from the
night's traced export (rank/*.tag-all.musicxml: the same 180 / 37 as compare/*.musicxml); the export logs' refusals."""
import re, xml.etree.ElementTree as ET
from common import *
def run(plate, f):
    root = ET.parse(str(f)).getroot()
    names = {p.get("id"): (p.findtext("part-name") or "?") for p in root.iter("score-part")}
    by_part = collections.Counter(); by_page = collections.Counter(); by_pp = collections.Counter(); tot = 0; chord = 0
    pitches = collections.Counter(); notes_total = 0
    for part in root.findall("part"):
        for n in part.iter("note"):
            if n.find("pitch") is not None:
                notes_total += 1
            for o in n.iter("other-notation"):
                t = o.text or ""
                if t.startswith("reengrave:guessed") and '"rule":"far_head_ledger_unread"' in t:
                    rg = n.get("rg") or ""
                    pg = int(rg.split("/")[1]) if rg.startswith("glyph/") else -1
                    tot += 1; by_part[names[part.get("id")]] += 1; by_page[pg] += 1; by_pp[(names[part.get("id")], pg)] += 1
                    if n.find("chord") is not None:
                        chord += 1
    return tot, by_part, by_page, by_pp, chord, notes_total
if __name__ == "__main__":
    for plate, f in (("litolff", NIGHT / "rank/litolff.tag-all.musicxml"), ("brahms", NIGHT / "rank/brahms.tag-all.musicxml")):
        tot, bp, bg, bpp, ch, nt = run(plate, f)
        print(plate, "far_head_ledger_unread notes", tot, "of", nt, "pitched notes; chord members", ch)
        print(" by part", dict(bp.most_common()))
        print(" by page", dict(sorted(bg.items())))
    for plate, f in (("litolff", "beethoven5-litolff-export.log"), ("brahms", "brahms1-breitkopf-export.log")):
        txt = open(NIGHT / "compare" / f).read()
        for m in re.finditer(r"[^\n]*stem_end_ink_unladdered[^\n]*", txt):
            print(plate, m.group(0)[:300])
