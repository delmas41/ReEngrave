"""ROADMAP 2.588 round 2 -- a word the reader saw and the lexicon refused, written as the word a sibling staff READ.

STAGED only. Two flags, each named for what it does (the first records ON by default, because `OMR_WORD_NEAR_MISS_CATALOG`, default ON, keeps the same readings; the second is default OFF):
  `OMR_KEEP_REFUSED_WORD_READINGS`  GATHER records, in each refused text candidate's abstention, every string the OCR gave (recording only).
  `OMR_WORD_NEAR_MISS_SIBLING`      ADJUDICATE: such a candidate whose own reading is within ONE letter of a word READ on another staff of the
                                    same system at the same place is that word, GUESSED (blue).

THE RULE AS A MUSICIAN WOULD SAY IT: dynamics and words stand up and down a system at one place (Sean 2026-12-16). Where the reader saw, on a staff, almost the word the other staves read at that
place, it is that word -- written blue, never plain. NEVER from a neighbour's ink alone (the candidate's own reading is the near miss); never where two different sibling words fit; never a word of four
letters or fewer; never over a window that holds a note's flag or head; never a `pizz.` / `arco` or a tempo word (they are printed above their staff and go to the staff below -- not this rule's).
"One letter" is a measurement on Litolff p2 and Brahms p1, not a convention: it may only GUESS.
"""
from __future__ import annotations

import os
import re
import unicodedata
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

KEEP_ENV = "OMR_KEEP_REFUSED_WORD_READINGS"
NEAR_MISS_ENV = "OMR_WORD_NEAR_MISS_SIBLING"
#: letters of the sibling word, at least this many (a 4-letter word one letter off is another word: `arco`/`area`)
MIN_WORD_LETTERS = 5
MAX_EDITS = 1


def keep_readings_enabled() -> bool:
    """GATHER records each refused candidate's strings when `OMR_KEEP_REFUSED_WORD_READINGS` is on, OR when `OMR_WORD_NEAR_MISS_CATALOG` is
    (ROADMAP 2.602 round 3 part 2: the catalog near miss cannot work without the kept readings, so it keeps them itself). The ONE definition."""
    return os.environ.get(KEEP_ENV, "0").strip().lower() in ("1", "true", "yes", "on") or catalog_near_miss_enabled()


def near_miss_enabled() -> bool:
    return os.environ.get(NEAR_MISS_ENV, "0").strip().lower() in ("1", "true", "yes", "on")


def fold(text: str) -> str:
    t = unicodedata.normalize("NFD", text or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", t.lower())


def edits(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


# ---------------------------------------------------------------------------------------------------------------------------------
# ROADMAP 2.588 round 3 -- THE SAME PRINTED WORD, FOUND BY ITS INK. Flag `OMR_WORD_INK_ECHO`, default ON since 2026-12-18 (deny-list), one switch read
# in two stages: GATHER (`gather.gather_direction_words`) records on each READ word where its own ink stands again on the other staves of
# its system (`ink_echoes`); ADJUDICATE (`adjudicators/text._ink_echo_words`) writes the word there, GUESSED (blue).
#
# THE RULE AS A MUSICIAN WOULD SAY IT: a word printed up and down a system at one place (`cresc.` under the strings, `arco` over them) is
# the same word on every staff where the same letters stand at the same place -- written blue, never plain. A place is that word when
# the ink there holds the read word's letters, and the read word explains the ink there (both sides). NEVER over blank paper (the
# letters must be there), NEVER over other ink (a beam, a head, another word: the read word must explain what stands there), never
# where two different read words fit, never on a staff that already READ a word at that place, never a tempo word or a part name
# (each staff prints its own), never from a reading that carries a dynamic (`p cresc.`: the `p` is the dynamics reader's).
# Lines are not letters: the rows a staff line runs through and the columns a barline or long stem runs through (read from the ink
# there) are left out on both sides before the two are compared (Brahms `arco` printed across a staff's top line; a barline standing on
# every staff at one x is no word).
# WHERE EACH VALUE IS READ: the place -- the ink (the best match of the read word's own ink, searched near the same x and at the same
# height against the target staff's own lines as the read word stands against its own); what it says -- the read word's OCR (a
# different staff's ink, its own reading); which staff -- the target staff's own lines (the word stands to them as the read word stands to
# its staff, which the reader filed); the bar -- the target staff's own bar spans at the echo's left edge.
# ROUND 4 (flag `OMR_WORD_INK_ECHO_ALL_WORDS`, default ON since 2026-12-18; Sean 2026-12-18 "yes any word"): the same look may write ANY playing word, not
# only dynamic words. The sibling staff says WHERE to look, never WHAT is printed; the letters are the target staff's own ink (the best
# match of the read word's own ink: both sides of the match, recall and precision, at least ECHO_MIN). NEVER over blank paper; NEVER over
# another mark's ink (a detected notehead, flag, rest or accidental covering a quarter of the place -- the touching ink is the note's);
# NEVER `pizz.` / `arco` on a staff not KNOWN to be strings (Sean 2026-12-12: "Pizz can only belong to strings - never a timp"); never a
# technique word on a staff of another family; never where this staff already READ a word there. The ink test is a likeness of one
# staff's bitmap to another's, so it is only as strong as the word is long: a short word (`espr`) is a small template, weakest against
# a clump of beam, slur or head ink of the same size -- the added guards above exist for that, and the cost is measured, not assumed.
# CUT-OFFS ARE MEASUREMENTS (Litolff p6, Brahms p1, 2026-12-17): lost words 0.81-0.97, places with no such word at most 0.73; so the
# rule may only GUESS (blue).
# ---------------------------------------------------------------------------------------------------------------------------------
ECHO_ENV = "OMR_WORD_INK_ECHO"
#: an echo at least this alike is written (blue); below, kept in the record only
ECHO_MIN = 0.80
#: echoes below this are not recorded at all
ECHO_RECORD_FLOOR = 0.60
#: where to look: the read word's x +- this many staff spaces, its height against the target staff's lines +- `ECHO_DY_SPACES`
ECHO_X_SLACK_SPACES = 3.0
ECHO_DY_SPACES = 1.5
#: a template needs at least this much ink (px) once the staff-line rows are left out
ECHO_MIN_INK_PX = 60
#: a row of ink this much of the strip's width is a line running through (a staff line, a beam), not a letter
ECHO_LINE_ROW_SHARE = 0.5
#: a column of ink this much of a strip three words tall is a line running through (a barline, a long stem), not a letter
ECHO_LINE_COL_SHARE = 0.9


def echo_enabled() -> bool:
    """`OMR_WORD_INK_ECHO`, **default ON since 2026-12-18** (ROADMAP 2.588 round 3; dynamic words only; deny-list: only 0, false, no or off turns it off)."""
    return os.environ.get(ECHO_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: 2.588 r3c. THE ECHO'S REACH, in one place. Sean's 2026-12-16 ruling ("dynamics and words stand up and down a system at one place")
#: covers the dynamic words; whether the same closer look may write other playing words (arco, pizz., espr.) is his open question
#: (sheet `out/print/2588-r3/same_word_up_and_down_the_system.png`). False: the echo writes dynamic words only. True: every playing word.
ECHO_ALL_PLAYING_WORDS = False
#: the dynamic words, by their first letters (folded): crescendo, diminuendo, decrescendo, più, meno, poco, sempre, molto, morendo, smorzando
DYNAMIC_WORD_STARTS = ("cresc", "dim", "decresc", "piu", "meno", "poco", "sempre", "molto", "moren", "smorz", "calando", "perdend")


def is_dynamic_word(text: str) -> bool:
    """A word of loudness (cresc., dim., più ...), by its first letters."""
    return fold(text).startswith(DYNAMIC_WORD_STARTS)


#: 2.588 round 4 (Sean 2026-12-18, asked whether the closer look may be used for arco and espr.: "yes any word"). Its own switch, default ON
#: (landed 2026-12-18; unset is ON, `0` turns it off; allow-list: only 1, true, yes or on is ON). ON: the echo may write any playing word the text path accepted (its read rows are the
#: lexicon's), under the nevers in `_ink_echo_words`. OFF (`0`): the earlier reach, byte for byte (dynamic words only).
ALL_WORDS_ENV = "OMR_WORD_INK_ECHO_ALL_WORDS"


def echo_all_words_enabled() -> bool:
    return os.environ.get(ALL_WORDS_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: words only a STRING staff prints (Sean 2026-12-12: "Pizz can only belong to strings - never a timp"), by their first letters (folded):
#: pizz., a pizz., arco, col arco. The echo writes them only where the target staff's family is KNOWN to be strings.
STRING_ONLY_WORD_STARTS = ("pizz", "apizz", "arco", "colarco", "collarco")


def is_string_only_word(text: str) -> bool:
    """`pizz.` or `arco` (and `a pizz.`, `col arco`): a word only a string staff prints."""
    return fold(text).startswith(STRING_ONLY_WORD_STARTS)


#: ROADMAP 2.602 round 3 (default ON since 2026-12-19). `pizz.` / `arco` are never COPIED onto a staff whose instrument is KNOWN not to be a string staff
#: (Sean 2026-12-12: "Pizz can only belong to strings - never a timp"): the 2.303 part-1 copy (`OMR_UNREAD_WORD_SIBLING`) of a sibling staff's
#: `pizz.` onto a wind, brass or timpani staff's unread text line is refused and the line stays UNREAD (marked). A staff with no name, and a
#: string staff, are left as before.
STRING_WORDS_ONLY_ON_STRINGS_ENV = "OMR_COPY_PIZZ_ARCO_ONLY_TO_STRING_STAVES"


def string_words_only_on_strings_enabled() -> bool:
    return os.environ.get(STRING_WORDS_ONLY_ON_STRINGS_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def echo_reaches(text: str) -> bool:
    """Whether the echo may write `text`: a dynamic word always; any other playing word only when `ECHO_ALL_PLAYING_WORDS` or the round-4
    switch `OMR_WORD_INK_ECHO_ALL_WORDS` is on."""
    return ECHO_ALL_PLAYING_WORDS or echo_all_words_enabled() or is_dynamic_word(text)


#: 2.588 r3c (default OFF). A copied word must be found again on the staff's own ink: the 2.303 part-1 copy (`OMR_UNREAD_WORD_SIBLING`)
#: writes a sibling's READ word on an unread text line only where that word's letters were found there (`ink_confirms`). Litolff p6 bar 168:
#: `faster` (an `f` and beamed notes read as a word) copied to five staves where nothing of the kind is printed.
COPY_CONFIRM_ENV = "OMR_COPIED_WORD_FOUND_ON_ITS_STAFF"
#: the 2.303 copy already has its own witness on this staff (letters the detector boxed there, at the sibling word's place); the ink only
#: has to say the same letters stand there, so the bar is every echo recorded, not the bar for writing a word on its own (ECHO_MIN).
#: Measured on our plates (a NARROWING cut): Litolff p7 bar 175 Flute `più` echoes 0.76 and is printed; `faster` (p6 bar 168) has no echo at all.
COPY_CONFIRM_MIN = ECHO_RECORD_FLOOR


def copy_confirm_enabled() -> bool:
    """Its own switch; and always with the words read off the untouched page (ROADMAP 2.722): that reader files a misspelling it knows no word for as unread
    text, and another staff's word standing over it in the system is no evidence of what it says (Brahms p14 bar 281: `più p` under the Violas was given
    the Oboes' `dim.`). A word is written there only where its letters are found on this staff's own ink."""
    from . import page_words as _page_words
    return os.environ.get(COPY_CONFIRM_ENV, "0").strip().lower() in ("1", "true", "yes", "on") or _page_words.enabled()


def echoes_wanted() -> bool:
    """GATHER records `ink_echoes` when any rule that reads them is on."""
    return echo_enabled() or near_miss_enabled() or copy_confirm_enabled()


def _line_rows(strip: "Any") -> "Any":
    """The rows of a strip of ink that a staff line (or anything as long) runs through: ink across at least `ECHO_LINE_ROW_SHARE` of the
    strip's width, one row grown each side. Read from the ink where the word stands, never from the staff model's nominal rows."""
    import numpy as np
    from scipy import ndimage
    if strip.size == 0:
        return np.zeros(strip.shape[0], bool)
    rows = strip.mean(axis=1) >= ECHO_LINE_ROW_SHARE
    return ndimage.binary_dilation(rows, iterations=1) if rows.any() else rows


def _line_cols(strip: "Any") -> "Any":
    """The columns of a strip of ink that a barline or a long stem runs through: ink down at least `ECHO_LINE_COL_SHARE` of the strip's
    height (the strip is three times a word's height, so no letter is that tall), one column grown each side."""
    import numpy as np
    from scipy import ndimage
    if strip.size == 0:
        return np.zeros(strip.shape[1], bool)
    cols = strip.mean(axis=0) >= ECHO_LINE_COL_SHARE
    return ndimage.binary_dilation(cols, iterations=1) if cols.any() else cols


def _likeness(T: "Any", region: "Any", free: "Any") -> Optional[Tuple[float, float, float, int, int]]:
    """Best place of template T (lines already left out) in `region` (lines left out; `free` = its pixels no line runs through, 2-D):
    (score, recall, precision, dy, dx); score = min(recall, precision). recall: share of T's ink found there (1 px tolerance), counted
    only over T's pixels that land where no line runs; precision: share of the ink there, under T's footprint, that T explains."""
    import numpy as np
    from scipy import ndimage, signal
    if region.shape[0] < T.shape[0] or region.shape[1] < T.shape[1] or not T.any():
        return None
    Tf = T[::-1, ::-1].astype(float)
    Td = ndimage.binary_dilation(T, iterations=1)[::-1, ::-1].astype(float)
    Rf = region.astype(float)
    F = free.astype(float)
    Rd = ndimage.binary_dilation(region, iterations=1).astype(float) * F      # the tolerance never reaches into a line's rows
    hit = signal.fftconvolve(Rd, Tf, mode="valid")
    seen = signal.fftconvolve(F, Tf, mode="valid")
    rec = np.where(seen >= 0.5 * float(T.sum()), hit / np.maximum(seen, 1e-9), 0.0)     # most of the word on line rows: cannot tell
    num = signal.fftconvolve(Rf, Td, mode="valid")
    den = signal.fftconvolve(Rf, np.ones_like(Tf), mode="valid")
    prec = np.where(den > 0.5, num / np.maximum(den, 1e-9), 0.0)
    sc = np.minimum(rec, prec)
    iy, ix = np.unravel_index(int(np.argmax(sc)), sc.shape)
    return float(sc[iy, ix]), float(rec[iy, ix]), float(prec[iy, ix]), int(iy), int(ix)


def ink_echoes(ink: "Any", staves: Sequence[Any], box: Sequence[float], staff_index: int) -> List[Dict[str, Any]]:
    """Where the READ word in `box` (page px, corners), filed to page staff `staff_index`, stands again on the other staves of its system.
    `ink` is the page's ink (bool). One best place per other staff, score >= ECHO_RECORD_FLOOR: `{staff_on_page, box, score, recall,
    precision}`. Empty for a word inside its staff (between the lines). The place is searched near the same x and at the same height
    against each staff's own lines as the read word stands against its own; the rows a line runs through are left out on both sides."""
    import numpy as np
    by = {int(s.staff_index): s for s in staves}
    W = by.get(int(staff_index))
    if W is None or len(getattr(W, "line_ys", ()) or ()) < 2:
        return []
    x0, y0, x1, y1 = (int(round(float(v))) for v in box)
    H, Wd = ink.shape[:2]
    x0, x1 = max(0, x0), min(Wd, x1)
    y0, y1 = max(0, y0), min(H, y1)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return []
    if y0 >= W.bottom_y:
        ref, off = "below", y0 - W.bottom_y
    elif y1 <= W.top_y:
        ref, off = "above", y0 - W.top_y
    else:
        return []
    wsl = int(round(ECHO_X_SLACK_SPACES * float(W.line_spacing_px)))
    h = y1 - y0
    lt = _line_rows(ink[y0:y1, max(0, x0 - wsl):min(Wd, x1 + wsl)])
    ct = _line_cols(ink[max(0, y0 - h):min(H, y1 + h), x0:x1])
    T = ink[y0:y1, x0:x1] & ~lt[:, None] & ~ct[None, :]
    if int(T.sum()) < ECHO_MIN_INK_PX:
        return []
    out = []
    for S in staves:
        if S.system_index != W.system_index or S.staff_index == W.staff_index or len(getattr(S, "line_ys", ()) or ()) < 2:
            continue
        sp = float(S.line_spacing_px)
        base = S.bottom_y if ref == "below" else S.top_y
        ty = int(base + off)
        slack, dy = int(round(ECHO_X_SLACK_SPACES * sp)), int(round(ECHO_DY_SPACES * sp))
        rx0, rx1 = max(0, x0 - slack), min(Wd, x1 + slack)
        ry0, ry1 = max(0, ty - dy), min(H, ty + (y1 - y0) + dy)
        R = ink[ry0:ry1, rx0:rx1]
        lr = _line_rows(R)
        lc = _line_cols(ink[max(0, ry0 - h):min(H, ry1 + h), rx0:rx1])
        free = ~lr[:, None] & ~lc[None, :]
        b = _likeness(T, R & free, free)
        if b is None or b[0] < ECHO_RECORD_FLOOR:
            continue
        sc, rc, pr, iy, ix = b
        out.append({"staff_on_page": int(S.staff_index), "box": [rx0 + ix, ry0 + iy, rx0 + ix + (x1 - x0), ry0 + iy + (y1 - y0)],
                    "score": round(sc, 3), "recall": round(rc, 3), "precision": round(pr, 3)})
    return out


def ink_confirms(echoes: Iterable[Dict[str, Any]], staff_key: str, box: Sequence[float], floor: Optional[float] = None) -> bool:
    """2.588 round 3b: a copy of a READ word onto another staff is confirmed only where that word's own letters were found on THIS staff's
    ink (`ink_echoes`, score >= ECHO_MIN) at the place being written: the echo's box and `box` share rows and at least half the echo's
    width. Never confirmed from the reading alone (Litolff p8 Clarinet 218: a near reading of `sempre a`, itself a wrong reading)."""
    from . import page_words as _page_words
    if _page_words.enabled():                  # ROADMAP 2.722: a word is written by its shape at the bar for writing a word by its shape, never at a lower one because another staff prints it
        floor = None                           # (Brahms p14 bar 281: `dim.` over the printed `più p` 0.66, `più` itself 0.95)
    b = [float(v) for v in box]
    for e in echoes or ():
        if e.get("staff") != staff_key or float(e.get("score") or 0.0) < (ECHO_MIN if floor is None else floor):
            continue
        o = [float(v) for v in e["box"]]
        if min(b[3], o[3]) > max(b[1], o[1]) and min(b[2], o[2]) - max(b[0], o[0]) >= 0.5 * (o[2] - o[0]):
            return True
    return False


def near_miss(readings: Iterable[str], word_core: str) -> Optional[str]:
    """The reading (as read) that holds `word_core` within one letter -- the whole reading or a run of its words (`Pp crese,` holds `crese,`; `Bassop cresc.` holds `cresc.`) -- else None."""
    w = fold(word_core)
    if len(w) < MIN_WORD_LETTERS:
        return None
    for r in readings or ():
        toks = [t for t in str(r).split() if fold(t)]
        for i in range(len(toks)):
            for j in range(i + 1, len(toks) + 1):
                f = fold(" ".join(toks[i:j]))
                if f and edits(f, w) <= MAX_EDITS and len(f) >= MIN_WORD_LETTERS - 1:
                    return str(r)
    return None


# ---------------------------------------------------------------------------------------------------------------------------------
# ROADMAP 2.602 round 2 -- THE NEAR MISS OF A CATALOG WORD. Flag `OMR_WORD_NEAR_MISS_CATALOG`, default ON since 2026-12-19; read at ADJUDICATE
# (`adjudicators/text._catalog_near_miss_words`) over the refused readings `OMR_KEEP_REFUSED_WORD_READINGS` records; this switch keeps them itself (`keep_readings_enabled`).
#
# THE RULE AS A MUSICIAN WOULD SAY IT: the reader saw almost a word the score can print -- `CTESC.` for `cresc.`, `dimtn.` for `dimin.`
# -- so it is that word, written blue (GUESSED) carrying every catalog word it is close to. NEVER a word of four letters or fewer
# unless another staff of the system READ that word at the same place; NEVER a word across a barline; NEVER plain; close to two words
# stays two candidates (both written, blue, neither chosen); a string close to nothing stays refused.
# WHERE EACH VALUE IS READ: what it says -- the candidate's own OCR strings against the catalog (never a neighbour's word alone);
# where -- the candidate's own box (the reader's band and bar, as for any word); which staff -- the band rule's, as today (Basso/Bassi
# go to the lowest staff only under `OMR_BASSO_ON_THE_LOWEST_STAFF`).
# "CLOSE" IS A MEASUREMENT (2.602 r2, `benchmarks/words-and-dynamics-2602-2026-12/confusions.py`): letter swaps this reader makes,
# counted where one printed word was read on one staff and refused on another, on the sample pages that are NOT Sean's truth pages
# (Litolff 11, 16; Brahms 0, 5, 8, 12, 14, 19, 25). A swap seen at least twice is a class; a class costs CONFUSION_COST, any other
# letter 1; a word is within reach at REACH_PER_LETTER of its own length. It may only GUESS.
# ---------------------------------------------------------------------------------------------------------------------------------
CATALOG_ENV = "OMR_WORD_NEAR_MISS_CATALOG"
#: (printed, read) letter swaps seen at least twice, as classes: r/t on both plates (`CTESC.`: 11 Brahms, 2 Litolff); d/a (`Paolce`,
#: `aoice`), o/a, c/e (`crese`) on Brahms only.
CONFUSION_CLASSES: Tuple[str, ...] = ("rt", "da", "oa", "ce")
CONFUSION_COST = 0.34
REACH_PER_LETTER = 0.25
#: catalog entries shorter than this need a sibling staff's READ word at the same place
CATALOG_MIN_LETTERS = 5


def catalog_near_miss_enabled() -> bool:
    return os.environ.get(CATALOG_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


_CATALOG: Dict[Tuple[str, ...], Dict[str, str]] = {}


def catalog(languages: Optional[Iterable[str]]) -> Dict[str, str]:
    """Every single word a score in `languages` can print as a direction: the lexicon's TERMS, and the library's terms, abbreviations and
    variants printed in scores (not the library's `general` glue words, not instrument names), 4+ letters. folded form -> printed form."""
    key = tuple(sorted(languages)) if languages is not None else ("*",)
    if key in _CATALOG:
        return _CATALOG[key]
    from .. import direction_lexicon as DL, musical_terms as MT
    out: Dict[str, str] = {}
    for t in DL.TERMS:
        if len(fold(t)) >= 4:
            out.setdefault(fold(t), t)
    for t in MT.terms():
        if not t.printed_in_scores or t.instrument or t.category == "general":
            continue
        if languages is not None and t.language not in key:
            continue
        for form in (t.term,) + tuple(t.abbreviations) + tuple(t.variants):
            for tok in form.split():
                f = fold(tok)
                if len(f) >= 4:
                    out.setdefault(f, tok.lower())
    _CATALOG[key] = out
    return out


def _sub_cost(a: str, b: str) -> float:
    if a == b:
        return 0.0
    return CONFUSION_COST if any(a in k and b in k for k in CONFUSION_CLASSES) else 1.0


def close_cost(read: str, word: str) -> float:
    """The weighted edit distance from a read token to a catalog word: a swap inside a measured class costs CONFUSION_COST."""
    prev = [float(j) for j in range(len(word) + 1)]
    for i, ca in enumerate(read, 1):
        cur = [float(i)]
        for j, cb in enumerate(word, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + _sub_cost(ca, cb)))
        prev = cur
    return prev[-1]


def close_words(token: str, cat: Dict[str, str]) -> List[str]:
    """The catalog words (folded) a read token is close to: exact first; else every word within reach whose cost is within one class
    swap of the best."""
    f = fold(token)
    if len(f) < 4:
        return []
    if f in cat:
        return [f]
    hits = []
    for e in cat:
        if abs(len(e) - len(f)) > 2:
            continue
        d = close_cost(f, e)
        if d <= REACH_PER_LETTER * len(e):
            hits.append((d, e))
    if not hits:
        return []
    best = min(d for d, _ in hits)
    return sorted(e for d, e in hits if d <= best + CONFUSION_COST)


def catalog_near_miss(readings: Iterable[str], cat: Dict[str, str]) -> List[str]:
    """The catalog words (folded) any one of the candidate's readings is close to. A reading's tokens of 1-3 letters must be a connective
    or a dynamic letter as read (they are left out of the word); every longer token must be close to a catalog word, or the reading is
    nothing. Readings that disagree add their words together (`close to two entries stays two candidates`)."""
    from .. import direction_lexicon as DL
    glue = {fold(c) for c in DL.CONNECTIVE} | {"a"}
    dyn = set(DL._DYNAMIC_LETTERS)
    found: List[str] = []
    for r in readings or ():
        words: List[List[str]] = []
        ok = True
        for tok in str(r).replace("\n", " ").split():
            f = fold(tok)
            if not f:
                continue
            if len(f) <= 3:
                if f in glue or f in dyn:
                    continue
                ok = False
                break
            near = close_words(tok, cat)
            if not near:
                ok = False
                break
            words.append(near)
        if not ok or len(words) != 1:
            continue                                   # a phrase of two catalog words is not this rule's (one word only)
        for w in words[0]:
            if w not in found:
                found.append(w)
    return found
