"""How large is this edition printed, and how fine is its scan?  Measured from the FILE.

ROADMAP 2.607 (Sean, 2026-12-20: *"I don't want to use pocket size generally so we
should move to the larger version from now on."*).  The Beethoven 5 file the
reader was given is a pocket printing (page 4.8 x 6.4 in, about 16 pixels to a
staff space); a full-size scan of the same engraving sat beside it in the library
(9.0 x 12.0 in, about 31 pixels).  Nothing in the library said so.

``image_type`` in an edition's record ("Normal Scan", "Gray Scan"...) is IMSLP's
crowd label for the scan's COLOUR MODE, typed in by whoever uploaded it
(``docs/data-sources.md``: never key on it).  It says nothing about how large the
page is printed or how many pixels the scan spends on a staff space.  This module
answers both from the PDF itself and stores the answer in the edition's sidecar as
a ``scan`` block, written by the library's own writer.

What is measured (never read from the catalogue's words):

* the page size in inches (median of the sampled pages);
* the embedded scan image: pixels, bit depth (1-bit / grey / colour), and the
  effective dots per inch (image pixels over page inches);
* the pixels to a STAFF SPACE, by the staged gather's own render
  (``preprocessing.render_page`` at 600 dpi) and the shared staff finder
  (``staff_detector.detect_staves``) -- no second staff finder.  Reported at the
  render scale (what the reader sees) and at the scan's native scale (how fine the
  scan really is: a 300 dpi scan rendered at 600 is only upsampled), and in
  millimetres on paper (what the staff space is printed at, independent of the
  scan).

Sampling.  Covers, title leaves, blank versos, prefaces and critical notes sit at
the ends of a score; the music sits in the middle.  So up to ``SAMPLE_PAGES`` (5)
pages are taken evenly from the middle half of the book (25%-75%) -- five, because
one page can be a full-page plate or a text page and the median of five survives
two such strays.  Staves are searched on at most ``STAFF_PAGES`` (2) of them,
densest scan first (a blank or near-blank page compresses to almost nothing), and a
page on which the finder finds no staff is passed over for the next.

A PDF with no full-page image is not a scan: it is said to be ``vector`` (music
drawn as paths, or typeset text) and the scan facts are left out rather than
invented.  A text layer on a scan (an OCR layer) is reported separately.
"""
from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Iterable, Optional

from tools.library import score_library as lib

#: Bump when the meaning of a field changes; a block of an older version is re-measured.
SCHEMA = 1
SAMPLE_PAGES = 5
STAFF_PAGES = 2
RENDER_DPI = 600
#: An image counts as "the scan of the page" when it covers this much of the page.
FULL_PAGE_COVER = 0.6
MM_PER_INCH = 25.4

_COLOURSPACE_COMPONENTS = {"DeviceGray": 1, "CalGray": 1, "DeviceRGB": 3, "CalRGB": 3,
                           "DeviceCMYK": 4}


def sample_page_indexes(n_pages: int, sample: int = SAMPLE_PAGES) -> list[int]:
    """Pages from the middle half of the book, evenly spaced; all of a short book."""
    if n_pages <= sample:
        return list(range(n_pages))
    lo, hi = int(n_pages * 0.25), max(int(n_pages * 0.75) - 1, int(n_pages * 0.25))
    if hi - lo + 1 <= sample:
        return list(range(lo, hi + 1))
    step = (hi - lo) / (sample - 1)
    return sorted({round(lo + i * step) for i in range(sample)})


def _components(doc, xref: int, colourspace: str) -> int:
    n = _COLOURSPACE_COMPONENTS.get(colourspace)
    if n:
        return n
    if not colourspace:
        return 1                       # an image mask: one bit, no colour
    try:                               # ICCBased, Indexed, Separation: ask the image
        return int(doc.extract_image(xref).get("colorspace") or 1)
    except Exception:                  # noqa: BLE001
        return 1


def _page_facts(doc, index: int) -> dict:
    """What one page is made of, without decoding any image."""
    page = doc[index]
    w_in, h_in = page.rect.width / 72.0, page.rect.height / 72.0
    area = max(page.rect.width * page.rect.height, 1.0)
    best = None
    for img in page.get_images(full=True):
        xref, width, height, bpc, cs = img[0], img[2], img[3], img[4], img[5]
        try:
            rects = page.get_image_rects(xref)
        except Exception:              # noqa: BLE001
            rects = []
        cover = max((r.width * r.height for r in rects), default=0.0) / area
        if best is None or cover > best["cover"]:
            best = {"xref": xref, "px": (int(width), int(height)), "bpc": int(bpc or 1),
                    "cs": cs or "", "cover": cover}
    chars = len(page.get_text().strip())
    out = {"index": index, "page_in": (w_in, h_in), "chars": chars, "image": None,
           "stream": 0}
    if best and best["cover"] >= FULL_PAGE_COVER:
        n = _components(doc, best["xref"], best["cs"])
        bits = best["bpc"] * n
        try:
            out["stream"] = len(doc.xref_stream_raw(best["xref"]))
        except Exception:              # noqa: BLE001
            out["stream"] = 0
        out["image"] = {"px": best["px"], "bits": bits,
                        "colour": "1-bit" if bits == 1 else ("grey" if n == 1 else "colour")}
    return out


def _median(values: Iterable[float]) -> Optional[float]:
    values = list(values)
    return statistics.median(values) if values else None


def staff_space_px(pdf_path: Path, page_index: int, dpi: int = RENDER_DPI) -> Optional[float]:
    """Pixels to a staff space on one page, at the gather's own render.

    The shared finder's median line spacing over the staves it finds; None when it
    finds none (a text page, a plate).  Never a number from anywhere else.
    """
    from tools.omr.preprocessing import render_page
    from tools.omr.staff_detector import detect_staves

    staves = detect_staves(render_page(pdf_path, page_index, dpi=dpi)).staves
    spaces = [s.line_spacing_px for s in staves if len(s.line_ys) >= 5]
    return float(statistics.median(spaces)) if spaces else None


def measure_pdf(path: str | Path, *, staff_space: bool = True) -> dict:
    """The ``scan`` block for one PDF.  Reads the file; changes nothing."""
    import fitz  # type: ignore

    path = Path(path)
    block: dict = {"version": SCHEMA}
    with fitz.open(path) as doc:
        n = doc.page_count
        block["pages_total"] = n
        picks = sample_page_indexes(n)
        facts = [_page_facts(doc, i) for i in picks]
    block["pages_sampled"] = picks
    if not facts:
        block["kind"] = "empty"
        return block
    block["page_in"] = [round(_median(f["page_in"][0] for f in facts), 2),
                        round(_median(f["page_in"][1] for f in facts), 2)]
    scans = [f for f in facts if f["image"]]
    block["has_text_layer"] = sum(f["chars"] for f in facts) > 40 * len(facts)
    if len(scans) * 2 > len(facts):
        block["kind"] = "scan"
        block["image_px"] = [int(_median(f["image"]["px"][0] for f in scans)),
                             int(_median(f["image"]["px"][1] for f in scans))]
        bits = max(f["image"]["bits"] for f in scans)
        block["bit_depth"] = bits
        block["colour"] = ("1-bit" if bits == 1 else
                           "grey" if all(f["image"]["colour"] != "colour" for f in scans)
                           else "colour")
        block["dpi_effective"] = round(_median(
            f["image"]["px"][0] / f["page_in"][0] for f in scans))
    else:
        block["kind"] = "vector" if not scans else "mixed"
    if not staff_space:
        block["staff_space_owed"] = True
        return block

    # Densest scan first: a blank page compresses to almost nothing.
    order = sorted(facts, key=lambda f: -f["stream"]) if scans else facts
    measured: list[tuple[int, float]] = []
    for f in order[: STAFF_PAGES + 2]:
        try:
            sp = staff_space_px(path, f["index"])
        except Exception:              # noqa: BLE001 - a bad page must not abort the library
            sp = None
        if sp:
            measured.append((f["index"], sp))
        if len(measured) >= STAFF_PAGES:
            break
    if measured:
        sp = statistics.median(v for _, v in measured)
        block["staff_space_pages"] = sorted(i for i, _ in measured)
        block["staff_space_px_render"] = round(sp, 1)
        block["staff_space_mm"] = round(sp / RENDER_DPI * MM_PER_INCH, 2)
        if block.get("dpi_effective"):
            block["staff_space_px_scan"] = round(sp * block["dpi_effective"] / RENDER_DPI, 1)
    else:
        block["staff_space_not_found"] = True
    return block


# --------------------------------------------------------------------------
# recording and back-fill
# --------------------------------------------------------------------------


def is_current(sidecar: dict, *, staff_space: bool = True) -> bool:
    """Is the recorded block still the answer?  Same file bytes, same schema, and
    the staff space present if it is wanted (a block recorded without it is owed it)."""
    scan = sidecar.get("scan")
    if not scan or scan.get("version") != SCHEMA:
        return False
    if scan.get("sha256") != sidecar.get("sha256"):
        return False
    if staff_space and scan.get("staff_space_owed"):
        return False
    return True


def measure_edition(file_path: Path, *, staff_space: bool = True, force: bool = False) -> str:
    """Measure one library PDF and store the block in its sidecar.

    Returns "measured", "current" (nothing to do) or "failed".  Re-running is safe:
    a current block is left byte for byte as it is.
    """
    side = lib.sidecar_path(file_path)
    data = json.loads(side.read_text())
    if not force and is_current(data, staff_space=staff_space):
        return "current"
    try:
        block = measure_pdf(file_path, staff_space=staff_space)
    except Exception as exc:           # noqa: BLE001 - corrupt PDF: say so, go on
        block = {"version": SCHEMA, "kind": "unreadable", "error": str(exc)[:200]}
    block["sha256"] = data.get("sha256", "")
    if data.get("scan") == block:
        return "current"
    lib.set_sidecar_block(file_path, "scan", block)
    return "failed" if block.get("kind") == "unreadable" else "measured"


def iter_editions(work: str = "", root: Path | None = None):
    """(pdf path, sidecar dict) for every held edition PDF, optionally of one work."""
    for path in lib.iter_store_files(root):
        if path.suffix.lower() != ".pdf":
            continue
        side = lib.sidecar_path(path)
        if not side.exists():
            continue
        data = json.loads(side.read_text())
        if data.get("kind") != "edition":
            continue
        if work and data.get("work_id") != work:
            continue
        yield path, data


def measure_all(*, work: str = "", staff_space: bool = True, force: bool = False,
                limit: int | None = None, root: Path | None = None,
                progress: bool = False, max_long_side: float | None = None) -> dict:
    """Measure every held edition.  ``max_long_side`` (inches) restricts the slow
    staff-space pass to editions already measured as that small or smaller -- the
    zone where pocket and full size are told apart."""
    counts = {"measured": 0, "current": 0, "failed": 0}
    for i, (path, data) in enumerate(iter_editions(work, root)):
        if limit is not None and i >= limit:
            break
        if max_long_side is not None:
            page = (data.get("scan") or {}).get("page_in")
            if not page or max(page) > max_long_side:
                continue
        result = measure_edition(path, staff_space=staff_space, force=force)
        counts[result] += 1
        if progress and result != "current":
            print(f"  {result}: {path.name}", flush=True)
    return counts
