"""ROADMAP 2.454 -- a fresh GATHER of Litolff pages (master cells, shared detector cache) on THIS tree, then EXPORT traced, so the
census sees today's GATHER (the 20261210-night record predates 2.423/2.437/2.438/2.444/2.446/2.407 r6 GATHER landings).

    PYTHONPATH=. python3 benchmarks/litolff-pitch-by-cause-2026-12/gather_read.py --pages 1,2,3 --out DIR [--env OMR_X=1 ...]

Writes DIR/litolff-p<page>.{musicxml,boxes.json,record.json} for every page but the first (the opening page is context)."""
import argparse
import json
import os
import pathlib
import subprocess

from tools.omr.staged import lane_report as LR


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="1,2,3")
    ap.add_argument("--out", required=True)
    ap.add_argument("--env", action="append", default=[])
    ap.add_argument("--gathered", help="reuse a gathered record")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pages = [int(x) for x in a.pages.split(",")]
    env = dict(n.split("=", 1) for n in a.env)
    if a.gathered:
        rp = pathlib.Path(a.gathered)
    else:
        LR.CELL_MAP = LR.CELL_MAP_ROOT
        rp = LR.gather_one("litolff", "read", env, pages, out, dict(os.environ))
    for k, v in env.items():
        os.environ[k] = v
    from tools.omr.staged import export as E
    from tools.omr.staged.record_io import load_record
    result = load_record(str(rp))
    if "record" not in result:
        result = {"record": result, "summary": {}}
    boxes = LR.glyph_boxes(result["record"]["observations"])
    with LR.traced_export():
        xml, report = E.to_musicxml(result)
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    for p in pages[1:]:
        stem = "litolff-p%d" % p
        (out / (stem + ".musicxml")).write_text(xml)
        (out / (stem + ".boxes.json")).write_text(json.dumps({k: v for k, v in boxes.items() if v.get("page") == p}))
        (out / (stem + ".provenance.json")).write_text(json.dumps(dict(pages=pages, commit=head, env=env, gathered=str(rp))))
    (out / "litolff.record.json").write_text(json.dumps(result["record"], default=str))
    (out / "report.json").write_text(json.dumps(report, default=str, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
