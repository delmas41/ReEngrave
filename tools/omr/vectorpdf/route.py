"""Decides whether a PDF can be read from its own shapes, and reads it. Called by `tools.omr.staged`.

Taken only when the PDF was made by a computer, its music characters are ones we know by outline, and
staves are found. Anything else goes to the picture reader, which reads every kind of page.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Sequence

UNKNOWN_SHARE = 0.01  # of the music characters; each unknown one is still listed in the report


def can_read(pdf, pages: Sequence[int]) -> tuple[bool, str]:
    """(yes or no, why). The reason is empty for a scan: nothing about it is unusual."""
    import fitz
    from tools.omr.input_domain import ENGRAVED, classify_pdf_domain
    from . import glyphs, page
    try:
        doc = fitz.open(str(pdf))
    except Exception:  # noqa: BLE001 - the picture reader reports a PDF that cannot be opened
        return False, ""
    with doc:
        pages = [n for n in pages if 0 <= n < len(doc)]
        if not pages or doc.needs_pass:
            return False, ""
        step = max(1, len(pages) // 8)
        sample = pages[::step][:12]
        if classify_pdf_domain(Path(pdf), sample).verdict != ENGRAVED:
            return False, ""
        fitz.TOOLS.set_subset_fontnames(True)
        try:
            fonts = glyphs.Fonts(doc)
            seen = [page.read_page(doc, n, fonts) for n in sample]
        except Exception as e:  # noqa: BLE001 - a PDF built in a way we have not met
            return False, f"its shapes could not be taken apart ({type(e).__name__}: {e})"
        found = [g for p in seen for g in p.glyphs]
        if not any(g.name.startswith("head_") for g in found):
            return False, "its music font is not one we know"
        unknown = sum(g.name == "unknown" for g in found)
        if unknown > UNKNOWN_SHARE * len(found):
            return False, f"{unknown} of {len(found)} music characters are shapes we do not know"
        if not any(s.barlines for p in seen for s in p.systems):
            return False, "no staves with barlines were found in its drawing"
    return True, f"{len(found)} music characters on {len(seen)} pages looked at, {unknown} unknown"


def _paths(base, movements):
    """One movement takes the name given; several take the staged command's own -mvtN names."""
    from tools.omr.staged.movements import movement_path
    if len(movements) == 1:
        return [Path(base)]
    return [movement_path(base, m.number) for m in movements]


def summary(score) -> list[str]:
    r = score.report
    s = r["staff_bars"]
    total = sum(s.values())
    lines = [f"  {len(score.movements)} movement(s), {sum(r['bars'])} bars, {total} staff-bars: "
             f"{s.get('read', 0)} read, {s.get('placed', 0)} read with unprinted rests, "
             f"{s.get('check', 0)} doubtful (blue), {s.get('red', 0)} not read (red)"]
    for text in sorted({t for _, _, t in r["notes"] if "NOT in the file" in t or "not known" in t}):
        where = sorted({n for n, _, t in r["notes"] if t == text})
        lines.append(f"  page(s) {', '.join(map(str, where))}: {text}")
    if r["notes"]:
        lines.append(f"  {len(r['notes'])} thing(s) to look at, listed in the report")
    return lines


def run(pdf, pages, *, musicxml=None, lilypond=None, pdf_out=None, out=None, say=print) -> int:
    from . import musicxml as writer, score as scores
    score = scores.read(pdf, pages)
    for line in summary(score):
        say(line)
    if not score.movements:
        say("  no music was found on these pages")
        return 1
    report = json.dumps({"reader": "pdf-shapes", "source": Path(pdf).name, **score.report}, indent=1, default=str)
    if out:
        Path(out).write_text(report)
        say(f"wrote {out} (a report of this reading, not a staged record)")
    if not (musicxml or lilypond or pdf_out):
        return 0
    texts = [writer.write(score, i) for i in range(len(score.movements))]
    if musicxml:
        for p, t in zip(_paths(musicxml, score.movements), texts):
            p.write_bytes(t)
            say(f"wrote {p}")
        Path(str(musicxml) + ".coverage.json").write_text(report)
    if lilypond or pdf_out:
        base = lilypond or Path(pdf_out).with_suffix(".ly")
        pdfs = _paths(pdf_out, score.movements) if pdf_out else [None] * len(texts)
        for ly, text, target in zip(_paths(base, score.movements), texts, pdfs):
            _engrave(ly, text, target, say)
    return 0


def _trills_to_their_end(ly: str) -> str:
    """LilyPond ends a trill line where its last note starts; an empty chord after that note ends it there."""
    return re.sub(r"\\stop(Trill|Text)Span", r"<>\g<0>", ly)


# A tie from one player's line into a chord, or out of one: LilyPond ties only inside a line unless told to look
# over the whole staff.
TIES_ACROSS = ('\\layout { \\context { \\Voice \\remove "Tie_engraver" } '
               '\\context { \\Staff \\consists "Tie_engraver" } }')


def _ties_past_the_other_player(ly: str) -> str:
    """Where a player's line ends on a held note, the tie waits through the other player's notes, and no longer:
    waiting everywhere ties notes that are bars apart."""
    return re.sub(r"(\\stem(?:Up|Down) (?:<[^<>]*>|[a-z]+[,']*)[\d.]+ ~)((?:\s+[_^]\S+)*\s+(?:\|\s*(?:% \d+\s+)?)?)(?=s\d)",
                  r"\\set Staff.tieWaitForNote = ##t \1\2\\unset Staff.tieWaitForNote ", ly)


def _engrave(ly: Path, text: bytes, target, say):
    convert = shutil.which("musicxml2ly")
    if not convert:
        say("NO LILYPOND FILE: `musicxml2ly` (it comes with LilyPond) is not on PATH")
        return
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "score.musicxml"
        src.write_bytes(text)
        done = subprocess.run([convert, "-o", str(ly), str(src)], capture_output=True, text=True)
    if done.returncode or not ly.is_file():
        say(f"NO LILYPOND FILE: musicxml2ly exited {done.returncode}")
        return
    made = _ties_past_the_other_player(_trills_to_their_end(ly.read_text(encoding="utf-8")))
    longest = max(map(len, re.findall(r"<part-name>([^<]*)</part-name>", text.decode("utf-8"))), default=0)
    # LilyPond's own first-line indent cuts a long instrument name off at the edge of the page
    made = made.replace("\\score {", f"\\layout {{ indent = {10 + 2 * longest}\\mm }}\n{TIES_ACROSS}\n\\score {{", 1)
    ly.write_text(made, encoding="utf-8")
    say(f"wrote {ly}")
    if target is not None:
        from tools.omr.staged.__main__ import _render_pdf
        _render_pdf(ly, Path(target))
