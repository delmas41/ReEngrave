"""python3 -m tools.omr.vectorpdf score.pdf --out-dir DIR [--pages 0-9] [--pdf]"""
import argparse
import sys
from pathlib import Path

from . import route


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="tools.omr.vectorpdf", description="Read a computer-made PDF from its own shapes.")
    ap.add_argument("score")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--pages", default=None, help="0-based, e.g. 0-9; every page when left out")
    ap.add_argument("--pdf", action="store_true", help="also engrave each movement with LilyPond")
    a = ap.parse_args(argv)
    import fitz
    with fitz.open(a.score) as doc:
        pages = list(range(len(doc)))
    if a.pages:
        from tools.omr.staged.__main__ import parse_pages
        pages = parse_pages(a.pages)
    ok, why = route.can_read(a.score, pages)
    if not ok:
        print(f"cannot be read from its shapes: {why or 'it is a scan'}", file=sys.stderr)
        return 2
    d = Path(a.out_dir)
    d.mkdir(parents=True, exist_ok=True)
    stem = Path(a.score).stem
    return route.run(a.score, pages, musicxml=d / f"{stem}.musicxml", pdf_out=d / f"{stem}.pdf" if a.pdf else None,
                     out=d / f"{stem}.report.json")


if __name__ == "__main__":
    sys.exit(main())
