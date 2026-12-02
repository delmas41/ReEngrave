"""2.381: Sean's real judged heads (chord-value sheets 2026-11-30) + size-rules tile 9 + Litolff P4 m367 -> targets.json and run_main.sh."""
import collections
import json
import pathlib

HERE = pathlib.Path(__file__).parent
SHEETS = HERE.parent / "ledger-sheets"
REAL = {"eighth note": 0.5, "dotted quarter": 1.5, "quarter note": 1.0, "dotted half": 3.0, "half note": 2.0}
targets = []
for plate in ("brahms", "litolff"):
    m = json.loads((SHEETS / ("chord_value_undecided_%s_24.manifest.json" % plate)).read_text())
    a = json.loads((SHEETS / ("answers_chord_value_undecided_%s.json" % plate)).read_text())["answers"]
    for t in m["tiles"]:
        s = a[str(t["tile"])]
        if s in REAL:
            targets.append(dict(plate=plate, tile=t["tile"], glyph=t["glyph"], page=t["place"]["page"], sean=s, want=REAL[s],
                                box=t["box_page_px"], cls=t["detector_class"]))
targets.append(dict(plate="brahms", tile="size9", glyph="glyph/10/0/6/2/5", page=10, sean="eighth note", want=0.5,
                    box=[2257.47, 1927.2525, 2297.5275, 1998.1025], cls="noteheadBlackInSpace"))
targets.append(dict(plate="litolff", tile="P4m367-C", glyph="glyph/13/0/3/1/2", page=13, sean="(overnight look) C4 one flag", want=0.5, box=None, cls=None))
targets.append(dict(plate="litolff", tile="P4m367-G", glyph="glyph/13/0/3/1/7", page=13, sean="(overnight look) G3 eighth", want=0.5, box=None, cls=None))
(HERE / "targets.json").write_text(json.dumps(targets, indent=1))
bp = collections.defaultdict(list)
for t in targets:
    bp[(t["plate"], t["page"])].append(t["glyph"])
lines = ["#!/bin/zsh", "# 2.381 step 0: one saved page at a time on this tree; TAG names the output folder", 'cd "$(dirname $0)/../../.."',
         "export OMR_SURYA_KEEP_ALIVE=0", "TAG=${TAG:-main}", "mkdir -p out/print/note-length-2381/$TAG"]
for (p, pg), gs in sorted(bp.items()):
    lines.append("python3 out/print/note-length-2381/probe.py %s %d out/print/note-length-2381/$TAG/%s-p%d.json %s >> out/print/note-length-2381/$TAG/run.log 2>&1"
                 % (p, pg, p, pg, " ".join(gs)))
lines.append("echo ALLDONE >> out/print/note-length-2381/$TAG/run.log")
(HERE / "run_main.sh").write_text("\n".join(lines) + "\n")
print(len(targets), "targets on", len(bp), "pages")
