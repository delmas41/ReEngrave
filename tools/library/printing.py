"""Pocket or full size: the class of an edition's PRINTING, and the order that puts the largest first.

ROADMAP 2.607.  Pure functions over the ``scan`` block ``scan_measure`` stores in an
edition's sidecar; no PDF is opened here and nothing here imports the reader, so the
staged CLI can call :func:`pocket_notice` for one line without loading anything heavy.

THE RULE, in a musician's words (the numbers stand beside it, never in it):

    A pocket score is a page printed small -- a paperback's page, well under a
    conductor's score page.  It is told by the PAGE as printed on paper, never by
    the scan: a coarse scan of a large page is a large printing, and a fine scan of
    a small page is still a pocket one.  How fine the scan is (pixels to a staff
    space) is a separate fact, reported beside it and never part of the class.
    The staff space in millimetres on paper is reported beside the class too, but
    does not decide it: pocket scores print 0.6-1.0 mm and conductor's scores
    0.6-1.5 mm, so it overlaps (a dense 9.6 in page of Rachmaninoff holds 0.60).

    A page under 5 in is not called a printing at all: every such PDF we hold is a
    thumbnail scan whose resolution label is a placeholder, so its printed size
    cannot be known from the file ("unknown", never "pocket").

    The class WARNS and orders; it never refuses.  The boundary is tuned on the
    editions this library holds and there is no gap in them (CLAUDE.md §4: a
    cut-off is a measurement): the long side of the page runs continuously from
    6.4 in to 13 in with its sparsest stretch at 9.0 in, so the boundary sits
    there and a page within half an inch of it is said to be "near the boundary".
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Optional

from tools.library import score_library as lib

#: Boundary numbers (benchmarks/library-printing-size-2026-12/FINDINGS.md).
#: A page whose long side is under this is a small page; a conductor's score page is 11-14 in.
POCKET_PAGE_LONG_SIDE_IN = 9.0
#: Within this of the boundary the class is a guess either way and says so.
NEAR_BOUNDARY_IN = 0.5
#: Under this the PDF's page size is a placeholder (thumbnail scans), not a printing.
CREDIBLE_PAGE_LONG_SIDE_IN = 5.0

POCKET, FULL, UNKNOWN = "pocket", "full", "unknown"


def printed_class(scan: Optional[dict]) -> str:
    """"pocket" / "full" / "unknown" (not measured, or not a credible printed page).
    Decided by the printed page alone; never reads the scan's pixels."""
    if not scan or scan.get("kind") in (None, "empty", "unreadable"):
        return UNKNOWN
    page = scan.get("page_in")
    if not page:
        return UNKNOWN
    long_side = max(page)                    # a landscape page is still the long side
    if long_side < CREDIBLE_PAGE_LONG_SIDE_IN:
        return UNKNOWN
    return POCKET if long_side < POCKET_PAGE_LONG_SIDE_IN else FULL


def near_boundary(scan: Optional[dict]) -> bool:
    page = (scan or {}).get("page_in")
    return bool(page) and printed_class(scan) != UNKNOWN and \
        abs(max(page) - POCKET_PAGE_LONG_SIDE_IN) <= NEAR_BOUNDARY_IN


def printed_area_in2(scan: Optional[dict]) -> float:
    page = (scan or {}).get("page_in")
    return float(page[0] * page[1]) if page else 0.0


def fineness(scan: Optional[dict]) -> float:
    """Pixels to a staff space in the SCAN itself (native), 0 when not measured."""
    return float((scan or {}).get("staff_space_px_scan")
                 or (scan or {}).get("staff_space_px_render") or 0.0)


def printing_key(scan: Optional[dict]) -> tuple:
    """Sort key, larger is better: not-pocket, then the larger printing, then the finer scan."""
    cls = printed_class(scan)
    return (cls != POCKET, round(printed_area_in2(scan), 0), fineness(scan))


def describe(scan: Optional[dict]) -> str:
    """One plain phrase: ``pocket 4.8 x 6.4 in, staff space 0.67 mm, scan 15.8 px``."""
    cls = printed_class(scan)
    if cls == UNKNOWN or not scan or not scan.get("page_in"):
        return "printing not measured"
    w, h = scan["page_in"]
    bits = [f"{cls} {w:.1f} x {h:.1f} in" + (" (near the boundary)" if near_boundary(scan) else "")]
    if scan.get("staff_space_mm") is not None:
        bits.append(f"staff space {scan['staff_space_mm']:.2f} mm")
    if fineness(scan):
        bits.append(f"scan {fineness(scan):.0f} px to a staff space")
    return ", ".join(bits)


def pocket_label(scan: Optional[dict]) -> str:
    """"POCKET" for a pocket printing, else "" -- the name a listing carries."""
    return "POCKET" if printed_class(scan) == POCKET else ""


# --------------------------------------------------------------------------
# the editions of one work
# --------------------------------------------------------------------------


def scan_of(entry: dict) -> Optional[dict]:
    """The ``scan`` block of a catalogue entry: its own if the committed catalogue
    carries it, else the one in the sidecar beside the held file (None if neither)."""
    if entry.get("scan"):
        return entry["scan"]
    rel = entry.get("path")
    if not rel:
        return None
    try:
        side = lib.sidecar_path(lib.library_root() / rel)
        return json.loads(side.read_text()).get("scan") if side.exists() else None
    except (OSError, json.JSONDecodeError):
        return None


def editions_of_work(work_id: str, *, catalog: Optional[dict] = None,
                     sidecars: Optional[Iterable[dict]] = None) -> list[dict]:
    """Every held edition of ``work_id``, the largest printing with the finest scan
    first.  Each row is the edition's record with its ``scan`` block; the catalogue
    supplies them unless ``sidecars`` are given."""
    if sidecars is None:
        sidecars = (catalog if catalog is not None else lib.load_catalog()).get("entries", ())
    rows = []
    for e in sidecars:
        if e.get("kind") == "edition" and e.get("work_id") == work_id:
            rows.append(dict(e, scan=scan_of(e) or {}))
    rows.sort(key=lambda e: printing_key(e.get("scan")), reverse=True)
    return rows


def _siblings(pdf: Path) -> list[dict]:
    """Sidecars of the PDFs in the same work folder (one folder per work)."""
    out = []
    for side in sorted(pdf.parent.glob("*.json")):
        try:
            data = json.loads(side.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if data.get("kind") == "edition":
            data["_pdf"] = side.with_suffix(".pdf")
            out.append(data)
    return out


def pocket_notice(pdf_path: str | Path) -> Optional[str]:
    """ONE plain line when ``pdf_path`` is a held pocket-size source, naming the
    larger printing of the same work if the library holds one; else None.

    A warning only: it never refuses, never changes what is read, and says nothing
    for a file outside the library, an unmeasured one, or one that is not pocket.
    """
    pdf = Path(pdf_path).resolve()
    side = lib.sidecar_path(pdf)
    if not side.exists():
        return None
    try:
        data = json.loads(side.read_text())
    except (OSError, json.JSONDecodeError):
        return None
    scan = data.get("scan")
    if printed_class(scan) != POCKET:
        return None
    mine = f"{pdf.name} is a POCKET-SIZE printing ({describe(scan)})"
    better = [e for e in _siblings(pdf)
              if e.get("work_id") == data.get("work_id") and e["_pdf"].resolve() != pdf
              and printed_class(e.get("scan")) == FULL
              and printed_area_in2(e.get("scan")) > printed_area_in2(scan)]
    better.sort(key=lambda e: printing_key(e.get("scan")), reverse=True)
    if better:
        top = better[0]
        return (f"NOTE: {mine}; the library holds a larger printing of the same work: "
                f"{top['_pdf'].name} ({describe(top.get('scan'))}). Reading continues.")
    return f"NOTE: {mine}; the library holds no larger printing of this work. Reading continues."


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="List the held editions of a work, largest printing first.")
    ap.add_argument("--work", required=True, help="work_id, e.g. beethoven--symphony-5")
    args = ap.parse_args(argv)
    rows = editions_of_work(args.work)
    for e in rows:
        mark = pocket_label(e.get("scan"))
        print(f"  {mark:6} IMSLP{e.get('imslp_id', ''):<8} {describe(e.get('scan')):62} "
              f"{e.get('publisher', '')[:40]}")
    return 0 if rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
