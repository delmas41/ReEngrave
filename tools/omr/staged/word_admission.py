"""ROADMAP 2.602 round 2 -- three GATHER rules on the words the text reader READ, each behind its own switch, all default OFF. STAGED only.

They act in `gather.gather_direction_words`, right after `direction_text.read_directions` and before any row is filed: the facts they use
(the word's text, the lexicon's own reason for admitting it, the staff and system it was found on) all exist there.

1. `OMR_NO_WORD_OUTSIDE_SCORE_LANGUAGES` -- NO WORD FROM OUTSIDE THE SCORE'S LANGUAGES.
   As a musician says it: a Beethoven or Brahms score prints its directions in Italian, German or Latin; a word the reader saw that is a
   word only in another language (`faster`) is not a direction of this score. The lexicon admits any library word of five letters or more
   from any language (`direction_lexicon.OTHER_LANGUAGE_MIN_LETTERS`, flagged `other_language`); with this switch such a reading is
   REFUSED -- filed as a refused candidate with its string kept, never written. NEVER refuses a word of the score's own languages.
   Counted both ways on the sixteen-page sample (2.602 r2): 1 admitted (`faster`, Litolff p6 bar 168: an `f` and beamed notes), 0 printed.

2. `OMR_NO_LONE_A` -- NO LONE `a` READ FROM A NOTE.
   As a musician says it: `a` is a word only when it joins -- before a number (`a 2`), before the word it governs (`a tempo`, `a due`,
   `a piacere`: a library term that begins with `a`), before `poco` / `più` or the start of one (`poco a poco`, `poco a p`: cut by the window), or between a word and its repeat (`poco a poco`). An
   `a` that ends a phrase or stands before a word it does not govern (`sempre a`, `più a`, `a pizz.`) is the ink of a note or of a letter
   dynamic beside the word, not a printed `a`: the `a` is taken out of the reading and the rest stays READ. NEVER drops an `a` that joins;
   never touches a reading whose letters, run together, are one word (`a r c o`). Sample count (2.602 r2): 2 lone (`sempre A` Litolff p8,
   a notehead; `più a` Brahms p19, the foot of the `f` of `più f`), 0 printed; joined `a` kept: 15 `a 2`, 9 `poco a poco`.

3. `OMR_BASSO_ON_THE_LOWEST_STAFF` -- BASSO / BASSI NAME THE LOWEST STAFF.
   Sean 2026-12-19 (page-facts section 4): "basso and bassi can only ever refer to the lowest staff". A `Basso` / `Bassi` read inside a
   system is filed on the LOWEST staff of that system, wherever between the staves it is printed. NEVER from the side the word is printed
   on; never for any other name (`Vcl.` between two staves is not settled and stays where the band rule puts it). Sample count (2.602 r2):
   5 read; 3 move to the staff his truth gives (Litolff p4 s0, p6 s0, p6 s1), 1 already there (p9 s1), 1 not on a truth page (p11 s1);
   0 right -> wrong.
"""
from __future__ import annotations

import dataclasses
import os
import re
from typing import Any, Dict, List, Sequence, Tuple

OTHER_LANGUAGE_ENV = "OMR_NO_WORD_OUTSIDE_SCORE_LANGUAGES"
LONE_A_ENV = "OMR_NO_LONE_A"
BASSO_ENV = "OMR_BASSO_ON_THE_LOWEST_STAFF"

#: the names that can only be the lowest staff (Sean 2026-12-19), folded
LOWEST_STAFF_NAMES = ("basso", "bassi")
#: words after which an `a` joins though no library term starts `a <word>`: the repeat phrases cut by a window (`a poco` of `poco a poco`)
A_JOINS_BEFORE = ("poco", "piu")


def _on(env: str) -> bool:
    # ON by default (landed 2026-12-19, ROADMAP 2.602): deny-list, off only when 0/empty/false/no/off.
    return os.environ.get(env, "1").strip().lower() not in ("", "0", "false", "no", "off")


def other_language_enabled() -> bool:
    return _on(OTHER_LANGUAGE_ENV)


def lone_a_enabled() -> bool:
    return _on(LONE_A_ENV)


def basso_enabled() -> bool:
    return _on(BASSO_ENV)


def any_enabled() -> bool:
    return other_language_enabled() or lone_a_enabled() or basso_enabled()


def _fold(text: str) -> str:
    from ..musical_terms import fold
    return re.sub(r"[^a-z0-9]", "", fold(text or "").lower())


_A_HEADS: Tuple[str, ...] = ()


def _a_heads() -> Tuple[str, ...]:
    """The words an `a` governs in the terms library (`a tempo`, `a due`, `a piacere`, `a battuta` ...), folded."""
    global _A_HEADS
    if not _A_HEADS:
        from .. import musical_terms as MT
        heads = set()
        for t in MT.terms():
            for form in (t.term,) + tuple(t.abbreviations) + tuple(t.variants):
                toks = form.split()
                if len(toks) >= 2 and _fold(toks[0]) == "a":
                    heads.add(_fold(toks[1]))
        _A_HEADS = tuple(sorted(h for h in heads if h))
    return _A_HEADS


def drop_lone_a(text: str) -> str:
    """`text` with every lone `a` taken out (the rule above); `text` unchanged where every `a` joins."""
    toks = str(text or "").split()
    if not toks or _fold(text) in _whole_words():
        return text
    keep = []
    for i, t in enumerate(toks):
        if _fold(t) != "a":
            keep.append(t)
            continue
        nxt = _fold(toks[i + 1]) if i + 1 < len(toks) else ""
        prev = _fold(toks[i - 1]) if i > 0 else ""
        joins = (nxt[:1].isdigit() or nxt in _a_heads() or (nxt and any(w.startswith(nxt) for w in A_JOINS_BEFORE))
                 or (prev and nxt and prev.isalpha() and nxt.isalpha() and len(prev) > 2 and len(nxt) > 2 and prev == nxt))
        if joins:
            keep.append(t)
    return " ".join(keep)


_WHOLE: Tuple[str, ...] = ()


def _whole_words() -> Tuple[str, ...]:
    """Every single word of the lexicon and the library, folded: a reading whose letters run together into one is that word (`a r c o`)."""
    global _WHOLE
    if not _WHOLE:
        from .. import direction_lexicon as DL, musical_terms as MT
        _WHOLE = tuple(sorted({_fold(t) for t in DL.TERMS} | {_fold(t.term) for t in MT.terms() if " " not in t.term}))
    return _WHOLE


def names_the_lowest_staff(d: Any) -> bool:
    """A READ part name that can only be the lowest staff: `Basso` / `Bassi` (and their dotted spellings), never `Vcl.`."""
    if getattr(d, "category", None) != "part":
        return False
    toks = [_fold(t) for t in str(getattr(d, "text", "")).split() if _fold(t)]
    return bool(toks) and all(t in LOWEST_STAFF_NAMES for t in toks)


def apply(pws: Any, page_dict: Dict[str, Any], found: Sequence[Any], info: Dict[str, Any]) -> Tuple[List[Any], Dict[str, Any]]:
    """The three rules over one page's READ words. Returns (found, notes): `found` without the refused words, with the lone `a` taken out,
    and with Basso/Bassi on their system's lowest staff (the candidate moved with it, in `info["candidates"]`); `notes` per candidate index
    says what was done (`refused_other_language`, `lone_a_dropped`, `moved_to_the_lowest_staff`) for the row's detail."""
    from .. import direction_text as DT
    out: List[Any] = []
    notes: Dict[int, Dict[str, Any]] = {}
    cands = info.get("candidates")
    seen = info.setdefault("seen", {})
    ordered = sorted(pws.staves, key=lambda s: s.top_y)
    by_index = {s.staff_index: s for s in ordered}
    staff_dicts = DT._staff_dicts(page_dict)
    for d in found:
        ci = int(getattr(d, "candidate_index", -1))
        if other_language_enabled() and getattr(d, "other_language", False):
            notes[ci] = {"refused_other_language": d.text}
            if ci >= 0:
                seen.setdefault(ci, [])
                if d.text not in seen[ci]:
                    seen[ci] = [d.text] + list(seen[ci])
            continue
        if lone_a_enabled():
            t2 = drop_lone_a(d.text)
            if t2 != d.text:
                notes[ci] = {"lone_a_dropped": d.text}
                if not _fold(t2):
                    continue
                d = dataclasses.replace(d, text=t2)
        if basso_enabled() and names_the_lowest_staff(d):
            st = by_index.get(int(d.staff_index))
            if st is not None:
                lowest = [s for s in ordered if s.system_index == st.system_index][-1]
                if lowest.staff_index != st.staff_index:
                    sd = staff_dicts.get(lowest.staff_index)
                    m = DT._measure_at(DT._measure_spans(sd), int(d.x_page)) if sd else None
                    if m is not None:
                        notes.setdefault(ci, {})["moved_to_the_lowest_staff"] = [int(d.staff_index), int(lowest.staff_index)]
                        d = dataclasses.replace(d, staff_index=lowest.staff_index, measure_index=m)
                        if cands is not None and 0 <= ci < len(cands):
                            cands[ci] = dataclasses.replace(cands[ci], staff_index=lowest.staff_index, measure_index=m)
        out.append(d)
    return out, notes
