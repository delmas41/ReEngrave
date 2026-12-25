"""ROADMAP 2.647 -- read the documents as they stand (once per process: the four readers are cached, callers never change a list). Every item keeps the file and line it came from; nothing is retold.

Four kinds of item, each with a HEADLINE (what the index sorts on) and its place:
  * a DECISIONS line   -- its date, its headline, Sean's words as the file quotes them (`*"..."*`);
  * a ROADMAP row      -- its number, its title, the newest words of its status;
  * a page-facts bullet -- its section, its first sentence;
  * a FINDINGS heading -- its benchmark folder, the heading as written.
"""
from __future__ import annotations

import dataclasses
import functools
import pathlib
import re
from typing import Dict, Iterator, List, Optional, Tuple

from . import tables as T

ROOT = pathlib.Path(__file__).resolve().parents[2]
DECISIONS = "docs/DECISIONS.md"
ROADMAP = "ROADMAP.md"
PAGE_FACTS = "docs/page-facts.md"
LEDGER = "benchmarks/loss-ledger-2601-2026-12/FINDINGS.md"

_DATE = re.compile(r"(20\d\d-\d\d-\d\d)")
_QUOTE = re.compile(r'\*"(.+?)"\*')
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ROW = re.compile(r"^\| *(\d+\.\d+[a-z]?(?: */ *\d+\.\d+[a-z]?)*) *\| ?(.*)$")
_SWITCH = re.compile(r"\bOMR_[A-Z0-9_]{3,}\b")
_PROBE = re.compile(r"\b(?:Probe|Study) ([A-Z]{1,2}\d?)\b")
_LANE = re.compile(r"(?<![\d.])(\d\.\d{1,3}[a-z]?)(?![\d])")


@dataclasses.dataclass(frozen=True)
class Item:
    kind: str          # decision | row | fact | finding
    src: str           # path from the repository root
    line: int
    date: str          # YYYY-MM-DD or ""
    key: str           # the row number, the benchmark folder, the page-facts section, or the date
    headline: str
    body: str          # the whole line, row or bullet -- searched, never printed whole

    @property
    def where(self) -> str:
        return f"{self.src}:{self.line}"

    def quotes(self) -> List[str]:
        return _QUOTE.findall(self.body)


def _lines(root: pathlib.Path, rel: str) -> List[str]:
    p = root / rel
    return p.read_text(encoding="utf-8").split("\n") if p.is_file() else []


def _clip(s: str, n: int) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def decision_headline(line: str) -> str:
    """The headline of a DECISIONS line: its first bold run, else its words up to the first full stop."""
    body = line[2:] if line.startswith("- ") else line
    m = _BOLD.search(body[:700])
    if m and len(m.group(1)) > 12:
        return _clip(m.group(1), 240)
    body = re.sub(r"^\(?20\d\d-\d\d-\d\d[^·A-Za-z]*(· *\w+ *· *)?", "", body)
    return _clip(re.split(r"(?<=[a-z\)])\. |\.\*\* ", body, maxsplit=1)[0], 240)


@functools.lru_cache(maxsize=4)
def decisions(root: pathlib.Path = ROOT) -> List[Item]:
    out = []
    for i, ln in enumerate(_lines(root, DECISIONS), 1):
        if not ln.startswith("- "):
            continue
        d = _DATE.search(ln[:60])
        if not d:
            continue
        out.append(Item("decision", DECISIONS, i, d.group(1), d.group(1), decision_headline(ln), ln))
    return out


def row_title(rest: str) -> str:
    """A ROADMAP row's title: its opening bold run or capitals, up to the first bracket, colon-space or full stop."""
    s = rest.lstrip("* ")
    cut = re.search(r"\*\*|\(Sean|\(STAGED|\(Probe|\(ledger|: [a-z]| \| |(?<=[a-z\)])\. ", s[:420])
    return _clip(s[: cut.start()] if cut and cut.start() > 15 else s, 200)


def _first_state(text: str) -> Optional[str]:
    best, at = None, len(text) + 1
    for name, rx in T.STATE_WORDS:
        m = re.search(rx, text)
        if m and m.start() < at:
            best, at = name, m.start()
    return best


def _last_state(text: str) -> Optional[str]:
    best, at = None, -1
    for name, rx in T.STATE_WORDS:
        for m in re.finditer(rx, text):
            if m.start() > at:
                best, at = name, m.start()
    return best


def row_state(row: str) -> Tuple[str, str]:
    """(the state the row declares, the row's own last words). A search: the row is the truth.

    Old rows put the newest status FIRST, newer rows append it LAST, and nothing in a row says which it is. So both are
    read -- the first declared state in the status cell and the last in the row -- and where they differ BOTH are
    printed ("starts DROPPED, ends BUILT OFF"): the index never picks one.
    """
    parts = row.split(" | ")
    status = parts[-1] if len(parts) == 3 else ""
    head = _first_state(status[:220]) if status else None
    last = _last_state(row)
    tail = row.rstrip().rstrip("|").rstrip()
    if head and last and head != last:
        label = f"starts {head}, ends {last}"
    else:
        label = last or head or "see the row"
    return label, _clip(tail[-230:], 232)


CLOSING = ("DEAD", "DROPPED", "CLOSED", "PARKED")


def closing(label: str) -> bool:
    return any(w in label for w in CLOSING)


@functools.lru_cache(maxsize=4)
def rows(root: pathlib.Path = ROOT) -> List[Item]:
    out = []
    for i, ln in enumerate(_lines(root, ROADMAP), 1):
        m = _ROW.match(ln)
        if not m or m.group(1) == "item":
            continue
        d = _DATE.findall(ln)
        out.append(Item("row", ROADMAP, i, max(d) if d else "", m.group(1).replace(" ", ""), row_title(m.group(2)), ln))
    return out


@functools.lru_cache(maxsize=4)
def facts(root: pathlib.Path = ROOT) -> List[Item]:
    """page-facts bullets: a bullet runs from its `- ` to the next bullet, heading or blank line before one."""
    out, sec, cur = [], "", None
    L = _lines(root, PAGE_FACTS)

    def close():
        if cur:
            body = " ".join(x.strip() for x in cur[1])
            d = _DATE.findall(body)
            first = re.split(r"(?<=[a-z\)\"\*])[.;:] ", body[2:], maxsplit=1)[0]
            out.append(Item("fact", PAGE_FACTS, cur[0], max(d) if d else "", sec, _clip(first, 220), body))

    for i, ln in enumerate(L, 1):
        if ln.startswith("#"):
            close(); cur = None
            sec = ln.lstrip("# ").strip()
        elif ln.startswith("- "):
            close(); cur = (i, [ln])
        elif cur and ln.strip():
            cur[1].append(ln)
        elif cur and not ln.strip():
            close(); cur = None
    close()
    return out


@functools.lru_cache(maxsize=4)
def findings(root: pathlib.Path = ROOT) -> List[Item]:
    out = []
    for p in sorted((root / "benchmarks").glob("*/FINDINGS.md")):
        rel = p.relative_to(root).as_posix()
        folder = p.parent.name
        text = p.read_text(encoding="utf-8", errors="replace").split("\n")
        fence = False
        for i, ln in enumerate(text, 1):
            if ln.startswith("```"):
                fence = not fence
            if fence or not re.match(r"#{1,3} ", ln):
                continue
            head = ln.lstrip("# ").strip()
            d = _DATE.findall(head) or _DATE.findall(folder)
            # the heading plus the words under it, up to the next heading: searched for status words, never printed whole
            j = i
            while j < len(text) and not re.match(r"#{1,3} ", text[j]) and j - i < 12:
                j += 1
            out.append(Item("finding", rel, i, max(d) if d else "", folder, _clip(head, 400), head + " " + " ".join(text[i:j])))
    return out


def everything(root: pathlib.Path = ROOT) -> List[Item]:
    return decisions(root) + rows(root) + facts(root) + findings(root)


_MARK_RX = tuple((key, re.compile(rx, re.I)) for key, _name, rx in T.MARKS)


@functools.lru_cache(maxsize=None)
def _marks_of(headline: str) -> Tuple[str, ...]:
    return tuple(key for key, rx in _MARK_RX if rx.search(headline))


def marks_of(headline: str) -> List[str]:
    return list(_marks_of(headline))


def lanes_in(text: str) -> List[str]:
    return sorted(set(_LANE.findall(text)))


def probes_in(text: str) -> List[str]:
    return sorted(set(_PROBE.findall(text)))


def switches_in(text: str) -> List[str]:
    return sorted(set(_SWITCH.findall(text)))


def newest_cause_recount(root: pathlib.Path = ROOT) -> Optional[Item]:
    """The newest ledger section whose heading says the ledger was counted BY CAUSE."""
    c = [f for f in findings(root) if f.src == LEDGER and re.search(r"\bBY CAUSE\b", f.headline) and "recount" in f.headline.lower()]
    return max(c, key=lambda f: (f.date, f.line)) if c else None


def causes(root: pathlib.Path = ROOT) -> Tuple[Optional[Item], List[Tuple[str, str, str]]]:
    """(the recount section, [(cause, Litolff count, Brahms count)]) read from that section's own `THE TABLE` bullet.

    Returns an empty list where the bullet is not in the form `name N+M | N+M (...); name ...` -- the caller then
    points at the section and says it could not be parsed; it never guesses a cause list.
    """
    sec = newest_cause_recount(root)
    if not sec:
        return None, []
    L = _lines(root, sec.src)
    i = sec.line
    para: List[str] = []
    while i < len(L) and not L[i].startswith("## "):
        if L[i].startswith("- THE TABLE"):
            para = [L[i]]
            i += 1
            while i < len(L) and L[i].startswith("  "):
                para.append(L[i]); i += 1
            break
        i += 1
    text = " ".join(x.strip() for x in para)
    text = re.sub(r"^- THE TABLE[^:]*:", "", text)
    prev = None
    while prev != text:                      # drop the bracketed asides, innermost first
        prev, text = text, re.sub(r"\([^()]*\)", "", text)
    out = []
    for part in text.split(";"):
        m = re.match(r"\s*(.+?)\s+(\d+(?:\+\d+)?)\s*\|\s*(\d+(?:\+\d+)?)", part)
        if m and re.search(r"[a-z]{3}", m.group(1)):
            out.append((m.group(1).strip(" .,"), m.group(2), m.group(3)))
    return sec, out


def count(n: str) -> int:
    return sum(int(x) for x in n.split("+"))
