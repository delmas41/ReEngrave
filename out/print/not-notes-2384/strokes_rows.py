"""2.384: the glyph_strokes rows (what page strokes lie in each box) of Sean's three rests and the two notes the flag lost. Look only."""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "note-length-2381"))
import probe as P  # noqa: E402

for plate, pg, g in (("litolff", 6, "glyph/6/0/0/9/1"), ("litolff", 6, "glyph/6/1/1/9/7"), ("litolff", 8, "glyph/8/0/8/7/0"),
                     ("litolff", 10, "glyph/10/0/7/9/9"), ("brahms", 12, "glyph/12/0/10/2/3")):
    d = P.cut(plate, pg)
    with open(d / "observations.jsonl") as f:
        for line in f:
            if '"%s"' % g in line and '"glyph_strokes"' in line:
                o = json.loads(line)
                print(plate, g, o["value"], json.dumps(o.get("detail"), default=str)[:700])
