"""ROADMAP 2.756 round 2 -- THE READER KNOWS A SCORE'S WORDS BEFORE IT READS ANY PAGE OF IT (STAGED GATHER; switch
`OMR_WORDS_LEARNED_FROM_THE_WHOLE_SCORE`, default ON 2027-01-01; needs `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE`).

CAUSE (the 12-31 page read). A word is known by its shape once three clean copies of it have been read, but only among the pages of ONE page read, which holds two to
four: `più`, `cresc.` and `a 2` had fewer than three alike copies there, so five words were lost or turned into dynamic letters. A musician has seen `cresc.` a hundred
times in the edition before bar 16.

THE RULE, as a musician says it. Before a score is read, every page of it is looked through once for its words only (`page_words.read_page`, the same reader, nothing
else run), and the clean copy of each exactly spelled word (`page_words.copies`) is kept. A read of any of its pages knows those words from the first page on; it ADDS
words, never takes away what a page knows by itself.
NEVER: a copy from unclear ink -- from another page a copy is used only where its ink stands FREE of all other ink, staff lines included (the letter
copier's test, 2.710), and it is one the words reader would cut for itself (spelled exactly, no dynamic run into it); never a word known that is printed fewer than three times
alike in the score (`page_words.patterns`, unchanged); never another score's copies (the store is keyed by the PDF's own bytes); never copies another version of the
reader made (the store is keyed by the reader's own source and the text readers present); never the pocket-size Litolff. A store that is missing, half built or stale is
not used, and the record says so (a `Q.LETTER_MOLD_FILL` row of kind `word_store` on the document).

WHERE. `library/_shared-records/word-stores/<pdf sha>-dpi600/<reader version>/`, one small file a page (the word cuts only, never a page picture) and `manifest.json`,
written last. Machine-local, never committed.
BUILD: `python3 -m tools.omr.staged.word_store build SCORE.pdf [--jobs 2]` (one page at a time in each job; a stopped build goes on where it was).

PATH: STAGED GATHER. No log, no quantity named: `gather.gather` loads the store and files what it found.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import pathlib
import resource
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import page_words as PW

DERIVED_CHECK = False
ENV = "OMR_WORDS_LEARNED_FROM_THE_WHOLE_SCORE"
#: this pass's own version: raise it when the pass itself changes what it keeps
PASS = 1
DPI = 600
ROOT = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/word-stores")
#: pages one build process reads before it ends and gives its memory back
PAGES_A_PROCESS = 6
#: editions no store is ever built from (Sean 2026-12-20 / 12-26: never the pocket-size Litolff)
NEVER_SCORES = ("imslp984073",)


def enabled() -> bool:
    """`OMR_WORDS_LEARNED_FROM_THE_WHOLE_SCORE`, ON by default since 2027-01-01; 0, false, no or off turn it OFF."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def active() -> bool:
    return enabled() and PW.enabled()


def score_id(pdf_path: Any) -> str:
    h = hashlib.sha256()
    with open(pdf_path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def reader_version() -> str:
    """The pass's number, the words reader's own source, the lexicon it spells against and the text readers on this computer: a change to any rebuilds."""
    omr = pathlib.Path(__file__).resolve().parents[1]
    h = hashlib.sha256(("pass %d %s" % (PASS, ",".join(PW.readers_available()))).encode())
    for f in (omr / "staged" / "page_words.py", omr / "direction_lexicon.py", omr / "apple_text" / "apple_text.m"):
        h.update(f.read_bytes())
    return "v" + h.hexdigest()[:12]


def store_dir(pdf_sha: str, root: Any = None) -> pathlib.Path:
    return pathlib.Path(root or ROOT) / ("%s-dpi%d" % (pdf_sha[:16], DPI)) / reader_version()


def _page_file(d: pathlib.Path, page: int) -> pathlib.Path:
    return d / ("p%04d.npz" % page)


def _save_page(d: pathlib.Path, page: int, cs: Sequence[Tuple[str, np.ndarray, str]], meta: Dict[str, Any]) -> None:
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / (".p%04d.%d.tmp.npz" % (page, os.getpid()))
    np.savez_compressed(tmp, meta=np.array(json.dumps(dict(meta, page=page, words=[[k, t] for k, _m, t in cs]))), **{"c%d" % i: m for i, (_k, m, _t) in enumerate(cs)})
    os.replace(tmp, _page_file(d, page))


def _load_page(f: pathlib.Path) -> Tuple[Dict[str, Any], List[Tuple[str, np.ndarray, str]]]:
    with np.load(f, allow_pickle=False) as z:
        meta = json.loads(str(z["meta"][()]))
        return meta, [(k, z["c%d" % i], t) for i, (k, t) in enumerate(meta["words"])]


def read_one_page(pdf_path: Any, page: int) -> Tuple[List[Tuple[str, np.ndarray, str]], Dict[str, Any]]:
    """The one cheap pass on one page: render, find the staves, read the words, cut the clean copies. No detector, no cells."""
    from ..preprocessing import render_page
    from ..staff_detector import detect_staves
    from . import dynamic_page_read as DPR
    pws = detect_staves(render_page(pdf_path, page, dpi=DPI))
    staves = PW.staves_of(pws)
    gray = DPR.gray_of(pws)
    if not staves or gray is None:
        return [], {"staves": len(staves), "sure": 0}
    lk = PW.read_page(gray, pws.page.binary, staves, page)
    cs, free = _copies_and_free(lk, pws.page.binary == 0)
    return cs, {"staves": len(staves), "sure": len(lk.sure), "free": free}


def _copies_and_free(lk: "PW.PageLook", ink: np.ndarray) -> Tuple[List[Tuple[str, np.ndarray, str]], List[bool]]:
    """`page_words.copies` of the page, word by word, and for each whether its ink also stands FREE of all other ink, staff lines included (the letter
    copier's test, `letter_molds._clean_pieces`). Kept on the store beside each copy."""
    from . import letter_molds as LM
    cs: List[Tuple[str, np.ndarray, str]] = []
    free: List[bool] = []
    for w in lk.sure:
        got = PW.copies([PW.PageLook(page=lk.page, png=lk.png, scale=lk.scale, staves=lk.staves, boxes=[], sure=[w], mac=True)])
        if not got:
            continue
        sp = min(lk.staves, key=lambda s: abs((s.top + s.bottom) - (w.box[1] + w.box[3]))).sp
        cs += got
        free += [bool(LM._clean_pieces(ink, w.box, sp)["free"])] * len(got)
    if not lk.mac:                                                # without the Mac's reader, `a 2` is copied from its boxes (`page_words.copies`)
        got = PW.copies([PW.PageLook(page=lk.page, png=lk.png, scale=lk.scale, staves=lk.staves, boxes=lk.boxes, sure=[], mac=False)])
        cs += got
        free += [False] * len(got)
    return cs, free


def _pages_of(pdf_path: Any) -> int:
    import fitz
    with fitz.open(pdf_path) as d:
        return len(d)


def build_pages(pdf_path: Any, pages: Sequence[int], d: pathlib.Path) -> None:
    for p in pages:
        if _page_file(d, p).exists():
            continue
        t = time.time()
        cs, meta = read_one_page(pdf_path, p)
        meta.update(seconds=round(time.time() - t, 1), peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 20 if sys.platform == "darwin" else 1 << 10)))
        _save_page(d, p, cs, meta)
        print("word store p%d: %d staves, %d sure words, %d clean copies, %.0f s, peak %d MB" % (p, meta["staves"], meta["sure"], len(cs), meta["seconds"], meta["peak_mb"]), flush=True)
        gc.collect()


def build(pdf_path: Any, *, jobs: int = 1, root: Any = None) -> pathlib.Path:
    """Every page of the score, then the manifest. At most two processes at once, each holding one page at a time and ending after `PAGES_A_PROCESS`
    pages: a process that reads page after page only grows (3.4 GB on its first page, 14 GB by its 27th on the Brahms)."""
    if any(n in pathlib.Path(pdf_path).name for n in NEVER_SCORES):
        raise SystemExit("word store: never from this edition (%s)" % pathlib.Path(pdf_path).name)
    sha = score_id(pdf_path)
    d, n, jobs = store_dir(sha, root), _pages_of(pdf_path), max(1, min(2, jobs))
    t = time.time()
    left = [p for p in range(n) if not _page_file(d, p).exists()]
    chunks = [left[i:i + PAGES_A_PROCESS] for i in range(0, len(left), PAGES_A_PROCESS)]

    def run(chunk: List[int]) -> int:
        return subprocess.run([sys.executable, "-m", "tools.omr.staged.word_store", "pages", str(pdf_path), str(d), *map(str, chunk)]).returncode
    with ThreadPoolExecutor(jobs) as pool:
        if any(list(pool.map(run, chunks))):
            raise SystemExit("word store: a build process failed; run the same command again to go on")
    metas = [_load_page(_page_file(d, p))[0] for p in range(n)]
    man = {"pdf": pathlib.Path(pdf_path).name, "pdf_sha256": sha, "reader_version": d.name, "dpi": DPI, "pages": n, "readers": PW.readers_available(),
           "copies": sum(len(m["words"]) for m in metas), "page_seconds": round(sum(m.get("seconds", 0) for m in metas)), "peak_mb": max(m.get("peak_mb", 0) for m in metas),
           "jobs": jobs, "wall_seconds_this_run": round(time.time() - t)}
    (d / "manifest.json").write_text(json.dumps(man, indent=1))
    print("word store built: %s" % json.dumps(man), flush=True)
    return d


@dataclass
class Store:
    pdf_sha: str
    version: str
    looks: Dict[int, "PW.PageLook"] = field(default_factory=dict)      # a page's look holding only its clean copies

    def before(self, page: int) -> List["PW.PageLook"]:
        """Every other page's copies, in page order (the page being read brings its own)."""
        return [self.looks[p] for p in sorted(self.looks) if p != page]

    def copies(self, read: Sequence["PW.PageLook"]) -> List[Tuple[str, np.ndarray, str]]:
        """The whole score's copies, the pages being read taken from the read itself: no page counted twice."""
        mine = {lk.page: PW.copies([lk]) for lk in read}
        return [c for p in sorted({*self.looks, *mine}) for c in (mine[p] if p in mine else self.looks[p].own_copies)]


def load(pdf_path: Any, root: Any = None) -> Tuple[Optional[Store], Dict[str, Any]]:
    """`(store, note)`. The store is None where there is none to trust, and the note says why: `no_pdf`, `none_built`, `built_by_another_reader`,
    `half_built`, `another_score`."""
    if not pdf_path or not pathlib.Path(pdf_path).is_file():
        return None, {"why": "no_pdf"}
    sha = score_id(pdf_path)
    d = store_dir(sha, root)
    note: Dict[str, Any] = {"score": sha[:16], "reader_version": d.name}
    man_f = d / "manifest.json"
    if not man_f.exists():
        others = sorted(x.name for x in d.parent.glob("v*") if x != d) if d.parent.exists() else []
        return None, dict(note, why="half_built" if d.exists() else "built_by_another_reader" if others else "none_built")
    man = json.loads(man_f.read_text())
    if man.get("pdf_sha256") != sha or man.get("reader_version") != d.name:
        return None, dict(note, why="another_score")
    st = Store(sha, d.name)
    for p in range(int(man["pages"])):
        if not _page_file(d, p).exists():
            return None, dict(note, why="half_built")
        meta, cs = _load_page(_page_file(d, p))
        clean = [c for c, free in zip(cs, meta.get("free") or []) if free]          # never a copy from unclear ink: it stands free of all other ink
        st.looks[p] = PW.PageLook(page=p, png=b"", scale=1.0, staves=[], boxes=[], sure=[], own_copies=clean)
    return st, dict(note, pages=int(man["pages"]), copies=sum(len(k.own_copies) for k in st.looks.values()), kept=int(man["copies"]))


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="word_store", description="Learn a score's words before it is read.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("pdf")
    b.add_argument("--jobs", type=int, default=1)
    b.add_argument("--root", default=None)
    w = sub.add_parser("pages")                                     # one short-lived process of a build
    w.add_argument("pdf")
    w.add_argument("dir")
    w.add_argument("page", type=int, nargs="+")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        build(a.pdf, jobs=a.jobs, root=a.root)
    else:
        build_pages(a.pdf, a.page, pathlib.Path(a.dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
