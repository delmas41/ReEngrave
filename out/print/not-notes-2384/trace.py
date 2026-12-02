"""2.384 step 0: trace ONE written mark through the saved record (look only, STAGED).
    python3 out/print/not-notes-2384/trace.py PLATE GLYPH  -> every row naming the glyph, and every glyph_box overlapping its box (detector class/conf)"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parent / "note-length-2381"))
import probe as P  # noqa: E402


def rows(d, kind):
    with open(d / ("%s.jsonl" % kind)) as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                pass


def main(plate, glyph):
    page = int(glyph.split("/")[1])
    d = P.cut(plate, page)
    obs = list(rows(d, "observations"))
    box = None
    for o in obs:
        if o.get("subject") == glyph and o.get("quantity") == "glyph_box":
            box = [float(v) for v in o["detail"]["bbox_page_px"]]
            print("BOX", glyph, o["value"][0], "score", round(o.get("score") or 0, 3), "by", o.get("reader"), "page box", [round(v) for v in box])
    print("box", box)
    near = []
    for o in obs:
        if o.get("quantity") == "glyph_box" and isinstance(o.get("value"), list) and box:
            v = [float(x) for x in o["detail"]["bbox_page_px"]]
            ix = min(v[2], box[2]) - max(v[0], box[0])
            iy = min(v[3], box[3]) - max(v[1], box[1])
            if ix > 0 and iy > 0:
                near.append(o)
    print("OVERLAPPING glyph_box rows:")
    for o in near:
        print("  ", o["subject"], o["value"][0], round(o.get("score") or 0, 3), o.get("reader"))
    subs = {glyph} | {o.get("subject") for o in near}
    for kind in ("observations", "abstentions", "verdicts"):
        print("==", kind)
        for r in rows(d, kind):
            s = r.get("subject")
            ss = s if isinstance(s, list) else [s]
            if any(x in subs for x in ss) and r.get("quantity") != "glyph_box":
                print(" ", json.dumps(P.brief(r), default=str)[:700], "|", ss[:3])


if __name__ == "__main__":
    main(*sys.argv[1:3])
