"""Surya margin-label worker — runs INSIDE .venv-surya, not in the repo's Python.

surya-ocr needs Python >= 3.10 and pulls torch + transformers; the host is 3.9
and the backend image has no business carrying a second vision stack. So the
reader runs out of process and talks JSON, the same shape `_omrned_worker.py`
uses for musicdiff and `maestro_bridge.py` for node.

NOTHING IN THE REPO MAY IMPORT THIS MODULE. It is executed as a standalone
script by an interpreter that has surya but NOT this project's dependencies.
Keep it free of `tools.*` imports.

Protocol — one JSON job on stdin, one JSON result on stdout:

    {"systems": [{"png_b64": "...", "staff_indices": [0, 1, 2],
                  "tick_ys": [40.0, 120.0, 200.0], "gutter_px": 70}]}

ONE PROCESS FOR THE WHOLE PAGE. Surya auto-spawns a llama.cpp server and loads a
650M GGUF on first use, which dominates everything else — about 70 s against
1.5 s per system afterwards. So every system on the page goes in one job.
"""
from __future__ import annotations

import base64
import io
import json
import re
import sys
from html import unescape

# Blocks whose centre is further than this fraction of the tick spacing from
# every tick are dropped. The crop reaches past the staves at top and bottom, so
# a page header read as an instrument is a real risk, and a wrong instrument is
# worse than none — it propagates through slots into a wrong clef.
_TOLERANCE = 0.5


def _text_of(block) -> str:
    """Surya 2 returns each block's content as HTML, not a plain string.

    A label arrives as `<p>Flauti</p>` and a two-line one carries a `<br>`, so
    tags become spaces rather than being deleted — else "Clarinetti<br>in C"
    reads as "Clarinettiin C" and the lexicon misses it.
    """
    html = getattr(block, "html", None) or getattr(block, "raw_label", "") or ""
    return unescape(re.sub(r"<[^>]+>", " ", html)).replace("\xa0", " ").strip()


class Unread(Exception):
    """ROADMAP 2.605. The reader was asked and never answered: a request to
    the llama.cpp server failed, or the server is gone. NOT "no text" --
    surya's client swallows a failed request and hands back an EMPTY block
    list with no flag of its own, which is how a dead server read as a blank
    margin and the label cascade fell to Tesseract (rule 8: a fallback never
    turns "cannot tell" into an answer)."""


class _WatchedManager:
    """The inference manager, watched: every request that came back FAILED is
    counted, and a server that no longer answers its own health check is
    seen BEFORE a crop is asked.

    The evidence is the request itself -- `BatchOutputItem.error`, which surya
    sets only when the HTTP call raised after its own retries
    (`openai_client._generate_one`) -- never the emptiness of the answer: a
    blank crop on a live server is an honest empty reading and stays one.
    """

    def __init__(self, manager):
        self._manager = manager
        self.failed = 0
        self.server_gone = False

    def __getattr__(self, name):                      # capacity(), start(), ...
        return getattr(self._manager, name)

    def _health_url(self):
        handle = getattr(getattr(self._manager, "backend", None), "handle", None)
        base = getattr(handle, "base_url", None)
        if not base:
            return None                                # not started yet
        return base[:-len("/v1")] if base.endswith("/v1") else base

    def alive(self) -> bool:
        url = self._health_url()
        if url is None:
            return True
        from surya.inference.backends.spawn import probe_health  # noqa: PLC0415
        return probe_health(url)

    def generate(self, batch):
        if self.server_gone or not self.alive():
            self.server_gone = True
            raise Unread("server unreachable")
        outputs = self._manager.generate(batch)
        bad = sum(1 for o in outputs if getattr(o, "error", False))
        if bad:
            self.failed += bad
            if not self.alive():
                self.server_gone = True
                raise Unread("server unreachable")
        return outputs


def _ask(predictor, image):
    """`predictor([image], full_page=True)`, raising `Unread` when any request
    it made failed (the read may be missing blocks it never got back)."""
    watch = getattr(predictor, "manager", None)
    before = getattr(watch, "failed", 0)
    pages = predictor([image], full_page=True)
    if isinstance(watch, _WatchedManager):
        if watch.server_gone:
            raise Unread("server unreachable")
        if watch.failed > before:
            raise Unread("request failed")
    return pages


def _lines_with_boxes(predictor, image) -> list[tuple[str, float, float, float]]:
    """`(text, y_centre, x_left, height)` for every block Surya reads.

    `full_page=True` is not optional: without it the predictor looks for layout
    regions, finds none on a bare margin strip, and returns nothing at all.

    `height` (the polygon's own y-extent) exists for `_assign`'s runaway-block
    gate below — Surya's layout step occasionally fails to segment a tall,
    dense margin at all and returns the WHOLE crop as one block, and only the
    block's own size says so; its y-centre looks like an ordinary label.
    """
    out: list[tuple[str, float, float, float]] = []
    for page in _ask(predictor, image):
        for block in getattr(page, "blocks", []) or []:
            if getattr(block, "skipped", False) or getattr(block, "error", None):
                continue
            text = _text_of(block)
            polygon = getattr(block, "polygon", None)
            if not text or not polygon:
                continue
            ys = [point[1] for point in polygon]
            xs = [point[0] for point in polygon]
            out.append((text, (min(ys) + max(ys)) / 2.0, min(xs), max(ys) - min(ys)))
    return out


def _lines(predictor, image) -> list[tuple[str, float, float]]:
    """`(text, y_centre, height)` — the margin reader's view, which needs no x."""
    return [(text, y, h) for text, y, _x, h in _lines_with_boxes(predictor, image)]


#: A block taller than this fraction of the WHOLE SYSTEM's tick span cannot be
#: one staff's label — measured on the two known runaway cases (Beethoven 5 /
#: imslp-575951 p.58, Mahler 5 p.163) against every correctly-split block on
#: Boléro's dense pages (`benchmarks/omr-margin-labels-blob-2026-09/FINDINGS.md`):
#: a real label's block, even a wrapped two-line one, never exceeds a small
#: fraction of the span it sits in, while Surya's failure mode is the ENTIRE
#: crop read as one block. See that file for the two populations.
_RUNAWAY_HEIGHT_FRACTION = 0.5


def _assign(lines, tick_ys, staff_indices) -> dict[int, str]:
    """Map each block to the staff whose tick it sits nearest.

    A block whose own height swallows most of the system's tick span is
    dropped outright, before the nearest-tick test — it is not a garbled
    READING of one staff's label, it is Surya's layout step failing to split
    the crop at all, and forcing it onto the nearest tick turns "the OCR did
    not segment" into "this staff plays the piccolo", a confident wrong
    instrument rather than an honest abstention.
    """
    if not tick_ys or len(tick_ys) != len(staff_indices):
        return {}
    span = max(tick_ys) - min(tick_ys) if len(tick_ys) > 1 else 0.0
    spacing = (span / (len(tick_ys) - 1)) if len(tick_ys) > 1 else float("inf")
    tolerance = spacing * _TOLERANCE
    height_cap = span * _RUNAWAY_HEIGHT_FRACTION if span else float("inf")

    per_staff: dict[int, list[tuple[float, str]]] = {}
    for text, y, height in lines:
        if height > height_cap:
            continue
        distances = [abs(y - t) for t in tick_ys]
        best = min(range(len(distances)), key=distances.__getitem__)
        if distances[best] > tolerance:
            continue
        per_staff.setdefault(staff_indices[best], []).append((distances[best], text))

    # A label wrapped over two lines ("Clarinetti" / "in C") lands as two blocks
    # on one staff; join them nearest-tick first so the instrument word leads.
    return {idx: " ".join(t for _, t in sorted(items))
            for idx, items in per_staff.items()}


#: ROADMAP 2.95. A block whose centre sits within this fraction of the gap
#: between two ADJACENT ticks of that gap's own midpoint is reported as
#: `between`, with the two staves it sits between and which one (if any)
#: `_assign` gave it to. It is only a REPORT: nothing here names a staff --
#: `staff_labels_surya.spread_shared_words` decides whether the word is shared,
#: on what the two staves themselves carry. A word centred on ONE staff is
#: half a gap from the midpoint, far outside this.
_MIDPOINT_TOLERANCE = 0.15


def _between(lines, tick_ys, staff_indices) -> list[dict]:
    """Blocks centred BETWEEN two adjacent ticks, with who `_assign` gave them to.

    ROADMAP 2.95. Brahms 1/i (Breitkopf 317803) prints `Hr.` once, centred
    between the two braced horn staves, with `(C)` beside the upper and `(Es)`
    beside the lower. Measured on pdf 26: the word is within 0.01 of the gap's
    midpoint on both systems, and `_assign` either DROPS it (half the LOCAL
    gap exceeds half the MEAN spacing) or hands it to whichever tick is
    nearer by 2 px of 120 -- so one staff reads `(C) Hr.` and the other a bare
    `(Es)`, or both read a bare crook. This reports the geometry; it changes
    no assignment.
    """
    if len(tick_ys) < 2 or len(tick_ys) != len(staff_indices):
        return []
    span = max(tick_ys) - min(tick_ys)
    spacing = span / (len(tick_ys) - 1)
    tolerance = spacing * _TOLERANCE
    height_cap = span * _RUNAWAY_HEIGHT_FRACTION
    order = sorted(range(len(tick_ys)), key=tick_ys.__getitem__)
    out = []
    for text, y, height in lines:
        if height > height_cap:
            continue
        for a, b in zip(order, order[1:]):
            lo, hi = tick_ys[a], tick_ys[b]
            gap = hi - lo
            if gap <= 0 or not (lo < y < hi):
                continue
            offset = (y - (lo + hi) / 2.0) / gap
            if abs(offset) <= _MIDPOINT_TOLERANCE:
                dists = [abs(y - t) for t in tick_ys]
                best = min(range(len(dists)), key=dists.__getitem__)
                out.append({"text": text, "upper": staff_indices[a],
                            "lower": staff_indices[b],
                            "offset": round(offset, 3),
                            "assigned_to": (staff_indices[best]
                                            if dists[best] <= tolerance
                                            else None)})
            break
    return out


def _read_crops(predictor, Image, crops: list[str]) -> list[dict]:
    """Plain OCR: one image in, its text out. No tick mapping.

    The second job this worker answers, added for `direction_text`. A margin
    crop holds a COLUMN of labels and has to be split by which staff each sits
    beside; a direction crop holds one word and has nothing to split. Sharing
    the process is the whole point — the 650M GGUF loads once either way, and
    it is the load that costs.

    Blocks are joined in READING order, top-to-bottom then left-to-right, so a
    phrase Surya breaks into two blocks (`espr.` / `e legato`) comes back as
    one string in the order it is printed.
    """
    out = []
    for b64 in crops:
        image = Image.open(io.BytesIO(base64.standard_b64decode(b64))).convert("RGB")
        try:
            lines = _lines_with_boxes(predictor, image)
        except Unread as exc:
            out.append({"text": "", "unread": str(exc)})
            continue
        except Exception as exc:                            # noqa: BLE001
            out.append({"text": "", "error": f"{type(exc).__name__}: {exc}"})
            continue
        lines.sort(key=lambda item: (round(item[1] / 20.0), item[2]))
        out.append({"text": " ".join(text for text, _y, _x, _h in lines).strip()})
    return out


def _handle(job, predictor, Image) -> dict:
    """One job in, one payload out. The whole of what a call does.

    Split out of `main` so a SERVE loop and a one-shot invocation run the
    SAME code -- a second copy would be a second thing to drift, and the
    one-shot path is the fallback the serve path degrades to.
    """
    systems = job.get("systems") or []
    crops = job.get("crops")

    if crops is not None:
        cap = job.get("max_tokens")
        if not cap:
            return {"crops": _read_crops(predictor, Image, crops)}
        # A word crop cannot need thousands of tokens; a looping decoder would
        # otherwise run to SURYA_MAX_TOKENS_FULL_PAGE (12288, 100-290 s).
        # Lowered for THIS job only and restored, so a margin-label job on
        # the same serving worker is untouched.
        from surya.settings import settings                # noqa: PLC0415
        old = (settings.SURYA_MAX_TOKENS_FULL_PAGE,
               settings.SURYA_MAX_TOKENS_BLOCK_CEILING)
        settings.SURYA_MAX_TOKENS_FULL_PAGE = min(old[0], int(cap))
        settings.SURYA_MAX_TOKENS_BLOCK_CEILING = min(old[1], int(cap))
        try:
            return {"crops": _read_crops(predictor, Image, crops)}
        finally:
            (settings.SURYA_MAX_TOKENS_FULL_PAGE,
             settings.SURYA_MAX_TOKENS_BLOCK_CEILING) = old

    if not systems:
        return {"error": "no systems supplied"}

    results = []
    for system in systems:
        image = Image.open(io.BytesIO(
            base64.standard_b64decode(system["png_b64"]))).convert("RGB")
        gutter = int(system.get("gutter_px") or 0)
        # Crop the gutter off, or Surya reads the staff-index digits drawn in it
        # and every system gains a label called "7".
        margin = image.crop((gutter, 0, image.width, image.height))
        tick_ys = [float(y) for y in system.get("tick_ys") or []]
        staff_indices = [int(i) for i in system.get("staff_indices") or []]

        try:
            lines = _lines(predictor, margin)
        except Unread as exc:
            results.append({"labels": {}, "between": [], "raw_lines": [],
                            "unread": str(exc)})
            continue
        except Exception as exc:                            # noqa: BLE001
            results.append({"labels": {}, "raw_lines": [],
                            "error": f"{type(exc).__name__}: {exc}"})
            continue

        labels = _assign(lines, tick_ys, staff_indices)
        results.append({
            "labels": {str(k): v for k, v in sorted(labels.items())},
            "between": _between(lines, tick_ys, staff_indices),
            # Kept because a mapping bug and an OCR failure are indistinguishable
            # in the label count, and only the raw text tells them apart. Height
            # rides along too: a block the runaway-height gate dropped is a
            # THIRD failure mode a bare text list can't tell from "OCR read
            # nothing here" or "assigned fine" — a mapping bug, an OCR miss, and
            # a rejected runaway all look identical in `labels` alone.
            "raw_lines": [{"text": t, "height": h, "y": y} for t, y, h in lines],
        })

    return {"systems": results}


def _use_private_state(argv) -> None:
    """`--state-dir DIR`: surya keeps its server's sentinel and lock in DIR, not
    in the machine-wide `~/.cache/datalab/surya` (ROADMAP 2.605).

    surya decides whether to ATTACH to a running server or SPAWN its own by
    reading the sentinel in `spawn._cache_dir()`, which is hardcoded with no
    setting. One shared sentinel meant every run on the machine attached to
    whichever run had started the server -- and that run's atexit stopped it
    under the others. With a directory of its own, a worker finds no sentinel,
    spawns its own server on a free port, never advertises it to another run,
    and its atexit stops only that one. Done here, at run time, in OUR process:
    the installed package is not edited. Without the argument nothing changes
    (the `--serve` keep-alive CLI still shares on purpose).
    """
    if "--state-dir" not in argv:
        return
    i = argv.index("--state-dir")
    if i + 1 >= len(argv):
        return
    from pathlib import Path                                # noqa: PLC0415
    from surya.inference.backends import spawn              # noqa: PLC0415
    state = Path(argv[i + 1])
    state.mkdir(parents=True, exist_ok=True)
    spawn._cache_dir = lambda: state


def main() -> int:
    """One-shot by default; `--serve` keeps the MODEL LOADED between jobs.

    ⚠️⚠️ THE SERVE MODE EXISTS BECAUSE THE MODEL LOAD IS PAID PER SPAWN AND
    NOTHING SHARES IT. Measured 2026-09-16 over 24 paired calls
    (`benchmarks/omr-surya-staged-cost-2026-09/FINDINGS.md`): a second
    `read_staff_labels_surya` in the SAME python process costs **+0.12 s MORE**
    than the first, not less -- there is no warm-cache discount, because every
    call spawns a fresh worker which spawns a fresh `llama-server`. A staged
    page pays that twice, once for margin labels and once for direction words.

    ⚠️ A RUN-PRIVATE `llama-server` VIA surya's OWN KEEP-ALIVE IS IMPOSSIBLE,
    checked in the venv rather than assumed: `surya.inference.backends.spawn.
    _cache_dir()` hardcodes `~/.cache/datalab/surya` with no environment
    override, so its sentinel is machine-global and any keep-alive server is
    SHARED -- the hazard CLAUDE.md records a session losing hours to. Keeping
    OUR worker alive instead keeps its own `llama-server` alive inside this
    process tree, and surya's atexit kills it when the session closes. So the
    saving is taken without ever touching shared state.

    One JSON job per line in, one JSON payload per line out. Line-delimited
    because a job is a single `json.dumps` with no embedded newlines, and
    `flush` after every write because the client is blocked on read.
    """
    from PIL import Image                                  # noqa: PLC0415
    from surya.inference import SuryaInferenceManager      # noqa: PLC0415
    from surya.recognition import RecognitionPredictor     # noqa: PLC0415

    _use_private_state(sys.argv[1:])

    if "--serve" in sys.argv[1:]:
        predictor = RecognitionPredictor(_WatchedManager(SuryaInferenceManager()))
        # Tell the client the model is up BEFORE it sends anything, so a slow
        # load is distinguishable from a hung worker.
        sys.stdout.write(json.dumps({"ready": True}) + "\n")
        sys.stdout.flush()
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                payload = _handle(json.loads(line), predictor, Image)
            except Exception as exc:                        # noqa: BLE001
                payload = {"error": f"{type(exc).__name__}: {exc}"}
            sys.stdout.write(json.dumps(payload) + "\n")
            sys.stdout.flush()
        return 0

    job = json.load(sys.stdin)
    predictor = RecognitionPredictor(_WatchedManager(SuryaInferenceManager()))
    payload = _handle(job, predictor, Image)
    json.dump(payload, sys.stdout)
    return 2 if payload.get("error") == "no systems supplied" else 0


if __name__ == "__main__":
    raise SystemExit(main())
