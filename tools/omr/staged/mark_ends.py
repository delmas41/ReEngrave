"""ROADMAP 2.656 round 2 -- what the exporter FILES while it writes: every mark it handled and what it did with it, every bar it wrote
and how, every decision of its own. PATH: STAGED. Pure helpers and the collector; decides nothing, files no row in the record, and no byte
of the written file depends on it (`export.to_musicxml` writes the same file whether or not anything reads the filing).

Sean (2026-12-25): "Yes wire the account into every read" / "I want to know everything that happens at every layer - not just what is
lost." (2026-12-24): "I don't want anything that's boxed or seen to be lost in the process. We can write it in red or blue, or even just
have a note in that spot."

WHAT IS FILED, AND BY WHOM (each row names the exporter function that filed it; `export` calls these at the place where the fact is known):

  marks      `{subject: [[what, why, by, to], ...]}` -- one row per thing the exporter did with a mark:
               PLACED   a note or rest put into its bar                    (`_place_notes`, the found-rest placers)
               GIVEN    set on the note or rest `to` (an accent, a pause, a staccato dot, a hairpin's end, an arc's end)
               USED     its reading went into another mark's value (a dot that lengthens its note, a sign that sets a pitch)
               REFUSED  not placed: `why` is the exporter's own reason word, as it counts it
               SPOT     not written as itself; a word or a dashed line stands at its spot in the file
               SAME     the exporter found a WRITTEN note on the same place (its two BOXES overlap: a box test, said as one)
  notes      `{glyph key: {bar, blue, copy, rest, rules}}` -- each `<note>` of the FILE that carries a mark's key, read off the written
             lines of its bar when the bar is closed (never from an intention): blue = the element carries the guess colour.
  bars       `{"page/system/staff/cell": {red: [words], notes, own, blue, doubled, part}}` -- each bar written from a staff's own cells,
             by its exact place (`own` = notes and rests the exporter wrote with no mark's key: what it supplied itself).
  held       `{glyph key: "page/system/staff/cell"}` -- the bar each placed note or rest stands in, whether or not it reached the file.
  staves     `{"page/system/staff": why}` -- a staff held out of the file (its bars are written red: unread), from the join's own lists.
  decisions  `[[rule, about, value, was, why], ...]` -- one row for each decision the exporter itself makes (`rule` = its function, or for
             what is read off the bar's written lines the function that writes it): each row once.

BOX OR INK. A row here records what the exporter DID with a subject; it reads no ink and no box. `to` is a subject key; `why` is a reason
word the code already holds at that point. Nothing here is a reading of the page.

A row is never invented: a site that has no reason files none, and the account (`layers`) then says "no reason on record" and counts it.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

DERIVED_CHECK = False

PLACED, GIVEN, USED, REFUSED, SPOT, SAME = "placed", "given", "used", "refused", "spot", "same_ink"
#: a mark that is a letter (or the whole sign) of a WORD the exporter put in a bar: `why` names the word in quotes, `to` is the bar (`cell/...`).
#: Whether that word is in the file is read from the bar's own written lines (`bars[...]["says"]`), never assumed.
IN_BAR = "in_bar"
_WORD_NAMED = re.compile(r"'([^']*)'")
WHATS = (PLACED, GIVEN, USED, REFUSED, SPOT, SAME)

BLUE = "#1F6FEB"
RED = "#D00000"

#: The stamp a rendered `<note>` carries from `export._measure_events_xml` until its bar is closed (`export._file_bar` removes it there).
#: An attribute, so every `<note[ >]` test of the exporter sees the element as before; never in the written file.
STAMP = ' rf="%s"'
_STAMP = re.compile(r' rf="([^"]*)"')
_NOTE_OPEN = re.compile(r"\s*<note[ >]")
_NOTE_ANY = re.compile(r"<note[ >]")
_OPEN_TAG = re.compile(r"<note\b([^>]*)>")
_RED = re.compile(r'<(words|bracket)\b[^>]*\bcolor="%s"[^>]*?(?:/>|>([^<]*))' % RED, re.I)
_GUESS = re.compile(r"reengrave:guessed (\{.*?\})\s*</other-(?:notation|direction)>", re.S)
_BLUE = 'color="%s"' % BLUE
_DYN = re.compile(r"<dynamics[^>]*>\s*<([a-z]+)(?:-dynamics>([^<]*)<)?")
_WORDS = re.compile(r"<words\b([^>]*)>([^<]*)</words>")


class Filing:
    """The collector one `export.to_musicxml` call fills. `paused` > 0 while the exporter renders something it throws away."""

    __slots__ = ("marks", "notes", "bars", "held", "staves", "decisions", "paused", "problems", "outside", "_seen")

    def __init__(self) -> None:
        self.marks: Dict[str, List[List[Any]]] = {}
        self.notes: Dict[str, Dict[str, Any]] = {}
        self.bars: Dict[str, Dict[str, Any]] = {}
        self.held: Dict[str, str] = {}
        self.staves: Dict[str, str] = {}
        self.decisions: List[List[Any]] = []
        self._seen: set = set()
        self.paused = 0
        self.problems: Dict[str, int] = {}
        #: bars written outside any staff's bar (a part not printed on a system; a staff held out): {"rule|page/system|what": [bars, notes]}
        self.outside: Dict[str, List[int]] = {}

    # ---- what the exporter calls ----
    def mark(self, sub: Any, what: str, why: Any = "", by: str = "", to: Any = None) -> None:
        if self.paused or not sub:
            return
        self.marks.setdefault(str(sub), []).append([what, str(why) if why is not None else "", by, str(to) if to else None])

    def retarget(self, old_to: str, word: str, new_to: str, new_word: str, by: str) -> int:
        """The exporter moved the word `word` out of bar `old_to` into bar `new_to` (as `new_word`): the letters filed to it follow. Returns how many."""
        if self.paused or (old_to == new_to and word == new_word):
            return 0
        n = 0
        for rows in self.marks.values():
            for r in rows:
                if r[0] == IN_BAR and r[3] == old_to and "; moved by " not in (r[1] or ""):       # a letter follows its word once
                    m = _WORD_NAMED.search(r[1] or "")
                    if m and m.group(1) == word:
                        r[1] = r[1].replace("'%s'" % word, "'%s'" % new_word, 1) + (
                            "; moved by %s from %s to the bar of its note" % (by, old_to) if old_to != new_to else "; moved by %s: joined with its other piece" % by)
                        r[3] = new_to
                        n += 1
        return n

    def decision(self, rule: str, about: Any, value: Any = None, was: Any = None, why: Any = "") -> None:
        if self.paused:
            return
        row = [rule, str(about) if about is not None else None, _short(value), _short(was), str(why) if why else ""]
        key = (row[0], row[1], str(row[2]))
        if key in self._seen:           # a pure rule the exporter runs more than once on one bar is one decision
            return
        self._seen.add(key)
        self.decisions.append(row)

    def staff(self, page: Any, system: Any, staff: Any, why: str) -> None:
        if not self.paused:
            self.staves.setdefault("%s/%s/%s" % (page, system, staff), why)

    def problem(self, name: str) -> None:
        if not self.paused:
            self.problems[name] = self.problems.get(name, 0) + 1

    def stamping(self) -> bool:
        return not self.paused

    def bar_outside(self, rule: str, page: Any, system: Any, what: str, lines: List[str], start: int) -> None:
        """A bar the exporter wrote for a part that has NO staff of its own on this system (`lines[start:]`): counted by the function that
        wrote it, the system, and what it wrote. No mark's key stands behind such a bar."""
        if self.paused:
            return
        row = self.outside.setdefault("%s|%s/%s|%s" % (rule, page, system, what), [0, 0, 0])
        row[0] += 1
        row[1] += sum(1 for i in range(start, len(lines)) if _NOTE_OPEN.match(lines[i]))
        row[2] += sum(len(_RED.findall(lines[i])) for i in range(start, len(lines)))

    def notes_filed(self) -> int:
        """Every `<note>` the filing knows of: in a staff's bar (with a mark's key or supplied), in a doubled staff's copy, in a bar outside."""
        return sum(b["notes"] + b["own"] + b["hidden"] for b in self.bars.values()) + sum(v[1] for v in self.outside.values())

    def check_against(self, xml: str) -> Dict[str, int]:
        """THE CONTROL: what the bars filed as they closed, against the finished file -- its notes, its bars, its red words and brackets.
        Returns `{what: file - filed}` for each that differs (empty: the filing is the file's own account)."""
        got = dict(notes_in_the_file_not_all_filed=len(_NOTE_ANY.findall(xml)) - self.notes_filed(),
                   bars_in_the_file_not_all_filed=xml.count("<measure ") - len(self.bars) - sum(v[0] for v in self.outside.values()),
                   red_marks_in_the_file_not_all_filed=len(_RED.findall(xml)) - sum(len(b["red"]) for b in self.bars.values())
                   - sum(v[2] for v in self.outside.values()))
        return {k: v for k, v in got.items() if v}

    def close_bar(self, key: str, lines: List[str], start: int, placed: Iterable[Any], part: str = "", doubled: bool = False) -> None:
        """The bar `lines[start:]` is complete: read what it holds (which marks' notes, blue or plain, its red words), take the stamps off
        its lines IN PLACE, and file it under its exact place `key`. `placed` = the keys of the notes and rests the exporter put in this
        bar's cell. A doubled staff's copy (`doubled`) is filed apart and never stands for the staff's own bar."""
        notes, own, blue_n, hidden = 0, 0, 0, 0
        bar_key = key + ("+" if doubled else "")
        about = "cell/" + key
        file_it = not doubled and not self.paused
        for i in range(start, len(lines)):
            ln = lines[i]
            if _NOTE_OPEN.match(ln):
                m = _STAMP.search(ln)
                tag = _OPEN_TAG.search(ln)
                attrs = tag.group(1) if tag else ""
                blue = _BLUE in attrs
                copy = 'print-object="no"' in attrs
                if m is None:
                    if copy:
                        hidden += 1         # a not-printed filler with no mark's key behind it (it keeps a voice's time, it says nothing)
                    else:
                        own += 1
                        if file_it:
                            what = ("a whole-bar rest" if 'measure="yes"' in ln else "a rest") if "<rest" in ln else "a note"
                            self.decision("_part_xml", about, "%s written with no mark's key behind it%s" % (what, ", blue" if blue else ""), None,
                                          "what the exporter supplies itself")
                else:
                    g = m.group(1)
                    lines[i] = ln = _STAMP.sub("", ln, count=1)
                    if not doubled and not self.paused:
                        rules = []
                        for gm in _GUESS.finditer(ln):
                            try:
                                j = json.loads(gm.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))
                            except ValueError:
                                continue
                            for one in [j] + list(j.get("also") or []):
                                rules.append([str(one.get("stage")), str(one.get("rule")), str(one.get("quantity"))])
                        cur = self.notes.get(g)
                        if cur is None or (cur["copy"] and not copy):
                            self.notes[g] = dict(bar=bar_key, blue=blue, copy=copy, rest="<rest" in ln, rules=rules)
                        if file_it:
                            for st_, rule_, q_ in rules:
                                if st_ == "EXPORT":
                                    self.decision(rule_, g, "written blue", None, q_)
                            if copy:
                                self.decision("_unison_copy_lines", g, "a not-printed copy for the other player's voice", None, "")
                            if "<time-modification>" in ln:
                                self.decision("_tuplet_for", g, "written as a tuplet member", None, "")
                    notes += 1
                if blue:
                    blue_n += 1
            elif _STAMP.search(ln):          # a stamp on a line that is not a note: never left in the file
                lines[i] = _STAMP.sub("", ln)
                self.problem("stamp_on_a_line_that_is_not_a_note")
        red: List[str] = []
        says: List[str] = []
        for i in range(start, len(lines)):
            ln = lines[i]
            if RED in ln or RED.lower() in ln:
                for m in _RED.finditer(ln):
                    red.append(((m.group(2) or "").strip() if m.group(1) == "words" else "bracket") or "?")
            if _NOTE_OPEN.match(ln):
                continue
            if "<attributes>" in ln:
                for tag, word in (("<clef", "a clef"), ("<key", "a key signature"), ("<time", "a time signature"), ("<transpose", "a transposition")):
                    if tag in ln:
                        says.append(word)
                        if file_it:
                            self.decision("_part_xml", about, "%s written at this bar%s" % (word, ", blue" if _BLUE in ln else ""), None, "")
            elif "<backup>" in ln:
                if file_it:
                    self.decision("_measure_xml", about, "written in two voices", None, "")
            elif "<direction" in ln:
                for m in _DYN.finditer(ln):       # a dynamic the format has no sign for is written by its letters (`<other-dynamics>sf`)
                    name = m.group(2).strip() if m.group(1) == "other" and m.group(2) is not None else m.group(1)
                    if name.startswith("{"):
                        # the FILE holds a writer's internal payload as the text of a dynamic (seen 2026-12-25 in bars with no note, written by
                        # the old empty-bar writer). The filing changes nothing: it says so, and the word the payload stood for is not counted written
                        if file_it:
                            self.problem("the_file_holds_an_internal_payload_as_the_text_of_a_dynamic")
                        name = "(an internal payload, not a dynamic)"
                    says.append("dynamic " + name)
                for m in _WORDS.finditer(ln):
                    if RED.lower() not in m.group(1).lower():
                        says.append("words " + m.group(2).strip()[:40])
                if "<wedge" in ln:
                    says.append("hairpin")
                if file_it:
                    for gm in _GUESS.finditer(ln):
                        try:
                            j = json.loads(gm.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))
                        except ValueError:
                            continue
                        if str(j.get("stage")) == "EXPORT":
                            self.decision(str(j.get("rule")), about, "written blue (a word or mark of the bar)", None, str(j.get("quantity")))
        if self.paused:
            return
        was = self.bars.get(bar_key)
        if was is not None:             # one printed bar written into two parts (a staff two parts share): one bar, every writing counted
            red, says = was["red"] + [r for r in red if r not in was["red"]], was["says"] + [w for w in says if w not in was["says"]]
            notes, own, blue_n, hidden = notes + was["notes"], own + was["own"], blue_n + was["blue"], hidden + was["hidden"]
            part = was["part"] if part in was["part"].split("+") else was["part"] + "+" + part
        self.bars[bar_key] = dict(red=red, notes=notes, own=own, blue=blue_n, hidden=hidden, doubled=bool(doubled), part=part, says=says)
        if not doubled:
            for g in placed:
                if g:
                    self.held[str(g)] = bar_key

    # ---- what a reader of the filing calls ----
    def summary(self) -> Dict[str, Any]:
        """The small counts `to_musicxml` puts in its report (`report["filed"]`); the rows themselves stay in the filing."""
        by_what: Dict[str, int] = {}
        for rows in self.marks.values():
            for r in rows:
                by_what[r[0]] = by_what.get(r[0], 0) + 1
        by_rule: Dict[str, int] = {}
        for d in self.decisions:
            by_rule[d[0]] = by_rule.get(d[0], 0) + 1
        return dict(marks=len(self.marks), rows=dict(sorted(by_what.items())), notes_in_the_file=len(self.notes),
                    notes_blue=sum(1 for n in self.notes.values() if n["blue"] and not n["copy"]),
                    copies=sum(1 for n in self.notes.values() if n["copy"]),
                    bars=len(self.bars), bars_with_a_red_mark=sum(1 for b in self.bars.values() if b["red"]),
                    supplied_by_the_exporter=sum(b["own"] for b in self.bars.values() if not b["doubled"]),
                    notes_of_a_doubled_staff=sum(b["own"] + b["notes"] for b in self.bars.values() if b["doubled"]),
                    bars_outside_a_staff=sum(v[0] for v in self.outside.values()), notes_filed=self.notes_filed(),
                    decisions=dict(sorted(by_rule.items())), problems=dict(sorted(self.problems.items())))

    def to_json(self) -> Dict[str, Any]:
        return dict(marks=self.marks, notes=self.notes, bars=self.bars, held=self.held, staves=self.staves, decisions=self.decisions,
                    problems=self.problems, outside=self.outside,
                    letters_filed=True)       # this exporter files each dynamic's letters with their word (`IN_BAR`); an older filing did not


def _short(v: Any, n: int = 80) -> Any:
    if v is None or isinstance(v, (bool, int, float)):
        return v
    s = v if isinstance(v, str) else json.dumps(v, default=str, sort_keys=True)
    return s if len(s) <= n else s[: n - 1] + "…"


def stamp_notes(out: List[str], glyphs: Sequence[Optional[str]]) -> bool:
    """Stamp each `<note>` chunk of `out` with the key of the mark it was written from (`glyphs`, one per `<note>`, None = no mark). False,
    and nothing stamped, where the two do not line up (the caller files that as a problem: the notes' ends are then 'not known')."""
    idx = [i for i, s in enumerate(out) if _NOTE_OPEN.match(s)]
    if len(idx) != len(glyphs):
        return False
    for i, g in zip(idx, glyphs):
        if g and not _STAMP.search(out[i].split(">", 1)[0]):
            out[i] = out[i].replace("<note", "<note" + STAMP % g, 1)
    return True


def strip(text: str) -> str:
    """`text` with every stamp removed (the last guard before a file leaves the exporter)."""
    return _STAMP.sub("", text) if ' rf="' in text else text


def bar_of(subject: str) -> Optional[str]:
    """`page/system/staff/cell` of a glyph or cell subject -- the bar it was boxed in (its own place; a note may be WRITTEN elsewhere)."""
    p = str(subject).split("/")
    if p[0] in ("glyph", "cell") and len(p) >= 5:
        return "/".join(p[1:5])
    return None
