"""ROADMAP 2.647 -- THE DOCUMENTATION INDEX: one command that answers "where is that written?" from the documents as they
stand today. It writes no page and keeps no copy, so it cannot go stale: every line it prints is a place
(`file:line`), the headline that stands there, and -- for Sean's rulings -- his words exactly as the file quotes them.

    python3 -m tools.docindex sean ledger line          # what has Sean said about X?  (his rulings, newest first)
    python3 -m tools.docindex mark                      # the marks, with how much is filed on each
    python3 -m tools.docindex mark stem                 # one mark: the page facts that own it, every lane and probe, open causes
    python3 -m tools.docindex lane 2.631                # one lane: its row, its rulings, its FINDINGS sections, its switches
    python3 -m tools.docindex probe CG                  # one probe or study of the loss ledger
    python3 -m tools.docindex losses                    # what we lose today by cause, largest first, and what was tried on each
    python3 -m tools.docindex waiting                   # questions waiting for Sean; those he passed over; those answered long ago
    python3 -m tools.docindex switch OMR_X              # is the switch on (from the code), since when, which lane
    python3 -m tools.docindex dead tremolo              # investigations closed, dead or "not a lane" -- check a brief against it
    python3 -m tools.docindex toc benchmarks/loss-ledger-2601-2026-12/FINDINGS.md     # the headings of one long file
    python3 -m tools.docindex --check                   # exit 1: a register pointer is dead, or a waiting line is not sorted

WHAT IS HAND-KEPT, AND ITS CHECK: `tables.py` (which words name which mark; the status words) and
`sean_questions.tsv` (for each question put to Sean: open, to ask, passed over, or answered and where). The fast-tier test
fails on a pointer that no longer finds its words; `--check` also lists every line of the documents that speaks of a
question to him and is in no row of the register. Everything else is read fresh on every call.

NEVER: this index decides nothing and measures nothing. A state it prints ("LANDED", "CLOSED") is the newest status word
it found in a ROADMAP row, printed beside the row's own last words; where it cannot tell it says "see the row".
"""
from __future__ import annotations

import functools
import pathlib
import re
import subprocess
import sys
from typing import Dict, List, Optional, Sequence, Tuple

from . import sources as S
from . import tables as T

REGISTER = pathlib.Path(__file__).with_name("sean_questions.tsv")
STATES = ("OPEN", "TO-ASK", "PASSED-OVER", "ANSWERED", "NOT-A-QUESTION")
FRONT_DOOR = "docs/find-an-answer.md"


def _p(*a):
    print(*a)


def _hit(text: str, words: Sequence[str]) -> bool:
    low = text.lower()
    return all(w.lower() in low for w in words)


def _line(it: S.Item, extra: str = "") -> str:
    tag = {"decision": it.date, "row": f"ROADMAP {it.key}", "fact": "page fact", "finding": it.key}[it.kind]
    return f"  {tag} -- {it.headline}{extra}\n      {it.where}"


# ---------------------------------------------------------------- sean
def cmd_sean(words: Sequence[str], root=S.ROOT) -> int:
    if not words:
        _p("usage: sean WORD [WORD ...]   (every word must stand in the ruling's line)"); return 2
    fa = [f for f in S.facts(root) if _hit(f.body, words)]
    de = [d for d in S.decisions(root) if _hit(d.body, words)]
    de.sort(key=lambda d: (d.date, -d.line), reverse=True)
    _p(f"PAGE FACTS naming {' + '.join(words)}: {len(fa)}   (docs/page-facts.md is the home of a convention)")
    for f in fa:
        _p(_line(f, f"   [{f.key}{', ' + f.date if f.date else ', UNDATED'}]"))
    _p(f"\nDECISIONS lines naming {' + '.join(words)}: {len(de)}, newest first   (his words as the file quotes them; OURS is ours)")
    for d in de:
        _p(_line(d))
        for q in d.quotes()[:6]:
            if len(q) > 3:
                _p(f'      Sean: "{S._clip(q, 300)}"')
    if not fa and not de:
        _p("  nothing found: try one word, or another word for the same mark (python3 -m tools.docindex mark)")
    return 0


# ---------------------------------------------------------------- mark
@functools.lru_cache(maxsize=4)
def _by_mark(root) -> Dict[str, List[S.Item]]:
    out: Dict[str, List[S.Item]] = {k: [] for k, _n, _r in T.MARKS}
    out["unsorted"] = []
    for it in S.everything(root):
        ks = S.marks_of(it.headline)
        for k in ks or ["unsorted"]:
            out[k].append(it)
    return out


def cmd_mark(args: Sequence[str], root=S.ROOT) -> int:
    bm = _by_mark(root)
    names = {k: n for k, n, _r in T.MARKS}
    if not args:
        _p("mark key          facts  rulings  rows  findings   name")
        for k in list(names) + ["unsorted"]:
            c = {x: sum(1 for i in bm[k] if i.kind == x) for x in ("fact", "decision", "row", "finding")}
            _p(f"  {k:<16} {c['fact']:>5} {c['decision']:>8} {c['row']:>5} {c['finding']:>9}   {names.get(k, 'headlines that name no mark (process, machines, tests)')}")
        _p("\nA headline is sorted by the words in it (tools/docindex/tables.py); one that names two marks stands under both.")
        return 0
    key = args[0]
    if key not in bm:
        near = [k for k, n in names.items() if key.lower() in k or key.lower() in n.lower()]
        if len(near) != 1:
            _p(f"no mark '{key}'. Marks: {', '.join(names)}, unsorted"); return 2
        key = near[0]
    words = args[1:]
    items = [i for i in bm[key] if _hit(i.body, words)] if words else bm[key]
    _p(f"== {names.get(key, key)} =={'  (also naming: ' + ' + '.join(words) + ')' if words else ''}")
    fa = [i for i in items if i.kind == "fact"]
    _p(f"\nTHE RULES THAT OWN IT -- page facts ({len(fa)}); a ruling newer than a fact is in the list below it")
    for f in fa:
        _p(_line(f, f"   [{f.date or 'UNDATED'}]"))
    de = sorted((i for i in items if i.kind == "decision"), key=lambda d: (d.date, -d.line))
    _p(f"\nHIS RULINGS AND OUR DECISIONS ({len(de)}), oldest first")
    for d in de:
        _p(_line(d))
    ro = sorted((i for i in items if i.kind == "row"), key=lambda r: [int(x) if x.isdigit() else 0 for x in re.split(r"\D+", r.key)[:2]])
    _p(f"\nLANES -- ROADMAP rows ({len(ro)}), by number; the state is the newest status word in the row, then the row's last words")
    for r in ro:
        st, tail = S.row_state(r.body)
        sw = S.switches_in(r.body)
        _p(f"  {r.key} [{st}] {r.headline}\n      {r.where}{'   switch ' + ', '.join(sw[:3]) if sw else ''}\n      ends: {tail}")
    fi = sorted((i for i in items if i.kind == "finding"), key=lambda f: (f.date, f.src, f.line))
    _p(f"\nPROBES, ROUNDS AND MEASUREMENTS -- FINDINGS headings ({len(fi)}), oldest first")
    for f in fi:
        _p(_line(f))
    sec, cs = S.causes(root)
    mine = [c for c in cs if key in S.marks_of(c[0])]
    _p(f"\nCAUSES OF LOSS STILL COUNTED ON IT ({len(mine)}) -- from {sec.where if sec else 'no recount found'}")
    for name, li, br in mine:
        _p(f"  {name}: Litolff {li} | Brahms {br}  (first losses + hanging)")
    return 0


# ---------------------------------------------------------------- lane / probe
def _branches(pat: str, root) -> List[str]:
    try:
        r = subprocess.run(["git", "-C", str(root), "branch", "-r", "--list", f"*{pat}*"], capture_output=True, text=True, timeout=20)
        return [b.strip() for b in r.stdout.splitlines() if b.strip()]
    except Exception:
        return []


def cmd_lane(num: str, root=S.ROOT) -> int:
    rx = re.compile(rf"(?<![\d.]){re.escape(num)}(?![\d])")
    ro = [r for r in S.rows(root) if num in re.split(r"/", r.key)]
    if not ro:
        _p(f"no ROADMAP row numbered {num}")
    for r in ro:
        st, tail = S.row_state(r.body)
        _p(f"ROADMAP {r.key} [{st}] {r.headline}\n  {r.where}   ({len(r.body):,} characters)\n  ends: {tail}")
        sw = S.switches_in(r.body)
        if sw:
            _p(f"  switches named in the row: {', '.join(sw)}   (python3 -m tools.docindex switch NAME)")
        pr = S.probes_in(r.body)
        if pr:
            _p(f"  probes named in the row: {', '.join(pr)}")
    de = sorted((d for d in S.decisions(root) if rx.search(d.body)), key=lambda d: (d.date, -d.line))
    _p(f"\nDECISIONS lines naming {num} ({len(de)}), oldest first")
    for d in de:
        _p(_line(d))
    fi = [f for f in S.findings(root) if rx.search(f.headline) or rx.search(f.key)]
    _p(f"\nFINDINGS sections naming {num} in their heading or folder ({len(fi)})")
    for f in fi:
        _p(_line(f))
    other = [r for r in S.rows(root) if rx.search(r.body) and r not in ro]
    _p(f"\nOther ROADMAP rows that name it ({len(other)}): {', '.join(r.key for r in other[:40])}")
    br = _branches(num, root)
    _p(f"\nBranches on the remote named for it ({len(br)}): {', '.join(br[:12])}")
    _p("  where its work is: git merge-base --is-ancestor <branch> origin/main && echo on main")
    return 0


def cmd_probe(name: str, root=S.ROOT) -> int:
    rx = re.compile(rf"\b(?:Probe|Study) {re.escape(name)}\b")
    fi = [f for f in S.findings(root) if rx.search(f.headline)]
    _p(f"FINDINGS sections of {name} ({len(fi)})")
    for f in fi:
        st = [n for n, w in T.STATE_WORDS if n in ("CLOSED", "DEAD", "DROPPED") and re.search(w, f.headline)]
        _p(_line(f, f"   [{st[0]}]" if st else ""))
    ro = [r for r in S.rows(root) if rx.search(r.body)]
    _p(f"\nROADMAP rows that name it ({len(ro)})")
    for r in ro:
        st, _t = S.row_state(r.body)
        _p(f"  {r.key} [{st}] {r.headline}\n      {r.where}")
    de = [d for d in S.decisions(root) if rx.search(d.body)]
    _p(f"\nDECISIONS lines that name it ({len(de)})")
    for d in de:
        _p(_line(d))
    return 0


# ---------------------------------------------------------------- losses
_STOP = set("a an the or and of on in its is not to by at as with for other more off than one another what where written wrong lost read never".split())


def cmd_losses(words: Sequence[str], root=S.ROOT) -> int:
    sec, cs = S.causes(root)
    if not sec:
        _p("no ledger section headed '... recounted BY CAUSE ...' found in " + S.LEDGER); return 1
    _p(f"THE NEWEST COUNT BY CAUSE: {sec.where}\n  {S._clip(sec.headline, 300)}")
    _p("  a fresh count: python3 -m tools.omr.staged.loss_ledger   (stage and reason per lost mark; the grouping by cause is the recount's)")
    if not cs:
        _p("  its table could not be read by this index (not in the form 'cause N+M | N+M; ...'): read the section itself."); return 1
    cs = sorted(cs, key=lambda c: -(S.count(c[1]) + S.count(c[2])))
    if words:
        cs = [c for c in cs if _hit(c[0], words)]
    rows, fi = S.rows(root), [f for f in S.findings(root) if f.src == S.LEDGER]
    _p("\nCAUSE (Litolff | Brahms, first losses + what hangs on them), largest first; under each, what is filed on the marks it names")
    for name, li, br in cs:
        ks = S.marks_of(name)
        sig = [w for w in re.findall(r"[a-z']{3,}", name.lower()) if w not in _STOP]
        need = min(2, len(sig))
        def share(h):
            return sum(1 for w in sig if re.search(rf"\b{re.escape(w)}", h.lower())) >= need and need > 0
        rr = [r for r in rows if share(r.headline)]
        ff = [f for f in fi if share(f.headline) and ("cause" in f.headline.lower() or "Probe" in f.headline)]
        _p(f"\n  {S.count(li) + S.count(br):>4}  {name}: {li} | {br}      marks: {', '.join(ks) or 'none named'}")
        if not rr and not ff:
            _p("        nothing filed under these words: look under its mark (python3 -m tools.docindex mark KEY) before calling it untouched")
        for r in rr[-8:]:
            _p(f"        ROADMAP {r.key} [{S.row_state(r.body)[0]}] {S._clip(r.headline, 110)}")
        for f in ff[-6:]:
            _p(f"        {S._clip(f.headline, 120)}   {f.where}")
    _p("\nThe lists under each cause are a word search of row titles and ledger headings -- a place to start reading, not a verdict.")
    return 0


# ---------------------------------------------------------------- waiting
def register(root=S.ROOT) -> List[Dict[str, str]]:
    out = []
    cols = ("state", "date", "src", "anchor", "answer_src", "answer_anchor", "note")
    for n, ln in enumerate(REGISTER.read_text(encoding="utf-8").split("\n"), 1):
        if not ln.strip() or ln.startswith("#"):
            continue
        cells = ln.split("\t")
        row = dict(zip(cols, cells + [""] * (len(cols) - len(cells))))
        row["_line"] = str(n)
        out.append(row)
    return out


def _find(root, rel: str, anchor: str, cache: Dict[str, List[str]]) -> int:
    """The line of `rel` that holds `anchor` word for word (0 = not found)."""
    if rel not in cache:
        cache[rel] = S._lines(root, rel)
    for i, ln in enumerate(cache[rel], 1):
        if anchor in ln:
            return i
    return 0


def question_lines(root=S.ROOT) -> List[Tuple[str, int, str]]:
    """Every line of the four live documents that speaks of a question owed to Sean, unanswered or passed over."""
    rx = re.compile(T.QUESTION_WORDS, re.I)
    out = []
    for rel in (S.DECISIONS, S.ROADMAP, S.PAGE_FACTS, S.LEDGER):
        for i, ln in enumerate(S._lines(root, rel), 1):
            for m in rx.finditer(ln):
                a, b = max(0, m.start() - 110), min(len(ln), m.end() + 110)
                out.append((rel, i, ln[a:b]))
    return out


def register_problems(root=S.ROOT) -> Tuple[List[str], List[Tuple[str, int, str]]]:
    """(dead pointers, question lines in no register row)."""
    cache: Dict[str, List[str]] = {}
    dead, covered = [], set()
    for r in register(root):
        if r["state"] not in STATES:
            dead.append(f"sean_questions.tsv:{r['_line']} unknown state {r['state']!r}")
        n = _find(root, r["src"], r["anchor"], cache)
        if not n:
            dead.append(f"sean_questions.tsv:{r['_line']} its words are no longer in {r['src']}: {r['anchor'][:70]!r}")
        covered.add((r["src"], n))
        if r["state"] == "ANSWERED":
            if not r["answer_src"] or not _find(root, r["answer_src"], r["answer_anchor"], cache):
                dead.append(f"sean_questions.tsv:{r['_line']} ANSWERED, but the answer's words are not in {r['answer_src'] or '(no file named)'}: {r['answer_anchor'][:70]!r}")
    loose = [(rel, i, s) for rel, i, s in question_lines(root) if (rel, i) not in covered]
    seen, uniq = set(), []
    for rel, i, s in loose:
        if (rel, i) not in seen:
            seen.add((rel, i)); uniq.append((rel, i, s))
    return dead, uniq


def cmd_waiting(words: Sequence[str], root=S.ROOT) -> int:
    cache: Dict[str, List[str]] = {}
    reg = [r for r in register(root) if _hit(r["anchor"] + r["note"], words)] if words else register(root)
    title = {"OPEN": "ASKED, NO ANSWER ON FILE", "TO-ASK": "OUR READING, NEVER PUT TO HIM (the file says it is owed)",
             "PASSED-OVER": "HE PASSED OVER IT -- not to be asked again unless it bites",
             "ANSWERED": "ANSWERED -- the line that still says 'waiting' is out of date; his answer is at the place named",
             "NOT-A-QUESTION": "SORTED AS NOT A QUESTION TO HIM (a line that only uses the words)"}
    for st in STATES:
        rs = sorted((r for r in reg if r["state"] == st), key=lambda r: r["date"], reverse=True)
        if st == "NOT-A-QUESTION" and not words:
            _p(f"\n== {title[st]}: {len(rs)} (python3 -m tools.docindex waiting WORD lists them)"); continue
        _p(f"\n== {title[st]}: {len(rs)}")
        for r in rs:
            n = _find(root, r["src"], r["anchor"], cache)
            _p(f"  {r['date']}  \"{S._clip(r['anchor'], 260)}\"\n      {r['src']}:{n or '?? WORDS NOT FOUND'}")
            if st == "ANSWERED":
                m = _find(root, r["answer_src"], r["answer_anchor"], cache)
                _p(f"      answer: \"{S._clip(r['answer_anchor'], 200)}\"  {r['answer_src']}:{m or '?? WORDS NOT FOUND'}")
            if r["note"]:
                _p(f"      (ours) {r['note']}")
    dead, loose = register_problems(root)
    _p(f"\n== LINES THAT SPEAK OF A QUESTION TO HIM AND ARE IN NO ROW OF THE REGISTER: {len(loose)}")
    for rel, i, s in loose[:400]:
        _p(f"  {rel}:{i}  …{S._clip(s, 230)}…")
    if dead:
        _p(f"\n== REGISTER ROWS WHOSE WORDS ARE GONE: {len(dead)}")
        for d in dead:
            _p("  " + d)
    _p("\nBefore asking him anything: python3 -m tools.docindex sean WORD ...   (and grep docs/page-facts.md)")
    return 0


# ---------------------------------------------------------------- switch
def cmd_switch(name: str, root=S.ROOT, since: bool = True) -> int:
    name = name.upper()
    try:
        from tools.omr.tests import test_flag_default_direction as FD   # the one derived roster of flags; never restated
        hits = [h for h in FD.default_on_flags() if name in h[2]]
    except Exception as e:                                               # pragma: no cover
        hits, _ = [], _p(f"  (the flag roster could not be read: {e})")
    _p(f"IN THE CODE (the truth; derived by tools/omr/tests/test_flag_default_direction.default_on_flags): {len(hits)}")
    for f, ln, flag, default, op, members, on in hits:
        _p(f"  {flag}: unset means {'ON' if on else 'OFF'}   ({f}:{ln}; default {default!r} {op} {sorted(members)})")
    if not hits:
        _p("  no predicate of that name is read from the environment in tools/ (retired, misspelt, or read another way: grep -rn NAME tools/)")
    names = sorted({h[2] for h in hits}) or [name]
    for nm in names[:6]:
        fl = [(i, l) for i, l in enumerate(S._lines(root, "docs/flags-2026-09.md"), 1) if l.startswith(f"| `{nm}`")]
        for i, l in fl:
            _p(f"\nTHE FLAG TABLE (kept in step with the code by a test): docs/flags-2026-09.md:{i}\n  {S._clip(l, 420)}")
        ro = [r for r in S.rows(root) if nm in r.body]
        _p(f"\nROADMAP rows naming {nm} ({len(ro)})")
        for r in ro:
            _p(f"  {r.key} [{S.row_state(r.body)[0]}] {r.headline}\n      {r.where}")
        de = sorted((d for d in S.decisions(root) if nm in d.body), key=lambda d: d.date)
        _p(f"DECISIONS lines naming {nm} ({len(de)})")
        for d in de:
            _p(_line(d))
        if since:
            try:
                r = subprocess.run(["git", "-C", str(root), "log", "--reverse", "--format=%ad %h %s", "--date=short", "-S", nm, "--", "tools"],
                                   capture_output=True, text=True, timeout=90)
                log = r.stdout.splitlines()
                if log:
                    _p(f"SINCE WHEN (git log -S {nm} -- tools): first {S._clip(log[0], 150)}\n  newest {S._clip(log[-1], 150)}   ({len(log)} commits)")
            except Exception:
                _p("  (git log timed out)")
    return 0


# ---------------------------------------------------------------- dead
@functools.lru_cache(maxsize=4)
def dead_items(root=S.ROOT) -> List[Tuple[S.Item, str]]:
    """(item, the words that close it): rows whose newest state is a closing one; headings and decision headlines that use a closing word;
    and every bullet of page-facts section 5 ("Tried and rejected")."""
    rx = re.compile(T.DEAD_WORDS, re.I)
    out = []
    for it in S.everything(root):
        if it.kind == "row":
            st, tail = S.row_state(it.body)
            if S.closing(st):
                out.append((it, f"[{st}] {tail}"))
        elif it.kind == "fact":
            if it.key.lower().startswith("5.") or "tried and rejected" in it.key.lower():
                out.append((it, S._clip(it.body, 300)))
        else:
            text = it.body if it.kind == "decision" else it.headline
            m = rx.search(it.headline) or (rx.search(text) if it.kind == "decision" else None)
            if m:
                m = rx.search(text)
                a = max(0, text.rfind(". ", 0, m.start()) + 2, m.start() - 200)
                b = text.find(". ", m.end())
                b = min(len(text), m.end() + 220 if b < 0 else b + 1)
                out.append((it, S._clip(text[a:b], 330)))
    return out


def cmd_dead(words: Sequence[str], root=S.ROOT) -> int:
    items = [(it, why) for it, why in dead_items(root) if _hit(it.body, words)]
    items.sort(key=lambda p: (p[0].date, p[0].src, p[0].line), reverse=True)
    _p(f"CLOSED, DEAD, DROPPED, PARKED OR 'NOT A LANE'{' naming ' + ' + '.join(words) if words else ''}: {len(items)}, newest first")
    _p("(a later line may have reopened one -- Sean, 2026-12-24: a first rule that fails goes back for another round; read the place before quoting it)")
    for it, why in items:
        _p(_line(it) + f"\n      closes: {why}")
    return 0


# ---------------------------------------------------------------- toc
def cmd_toc(path: str, root=S.ROOT) -> int:
    L = S._lines(root, path)
    if not L:
        _p(f"no such file: {path}"); return 2
    heads = [(i, ln) for i, ln in enumerate(L, 1) if re.match(r"#{1,3} ", ln)]
    _p(f"{path}: {len(L):,} lines, {len(heads)} headings")
    for (i, ln), nxt in zip(heads, heads[1:] + [(len(L) + 1, "")]):
        depth = len(ln) - len(ln.lstrip("#"))
        _p(f"{i:>6} {'  ' * (depth - 1)}{S._clip(ln.lstrip('# '), 200)}   [{nxt[0] - i} lines]")
    return 0


# ---------------------------------------------------------------- check
def front_door_problems(root=S.ROOT) -> List[str]:
    """Every file and every `python3 -m` module the front door names must exist."""
    out = []
    text = "\n".join(S._lines(root, FRONT_DOOR))
    if not text:
        return [f"{FRONT_DOOR} is missing"]
    for path in sorted(set(re.findall(r"`((?:docs|tools|benchmarks|data)/[\w./\-]+|[A-Z_]+\.md)`", text))):
        if not (root / path).exists():
            out.append(f"{FRONT_DOOR} names `{path}`, which is not in the tree")
    for mod in sorted(set(re.findall(r"python3 -m (tools\.[\w.]+)", text))):
        base = root / pathlib.Path(*mod.split("."))
        if not (base.with_suffix(".py").is_file() or (base / "__main__.py").is_file()):
            out.append(f"{FRONT_DOOR} names `python3 -m {mod}`, which is not in the tree")
    return out


def cmd_check(root=S.ROOT) -> int:
    dead, loose = register_problems(root)
    fd = front_door_problems(root)
    empty = [k for k, items in _by_mark(root).items() if not items]
    for d in dead + fd:
        _p("DEAD POINTER  " + d)
    for k in empty:
        _p(f"EMPTY MARK    '{k}' names no headline anywhere: its words in tools/docindex/tables.py are wrong")
    for rel, i, s in loose:
        _p(f"NOT SORTED    {rel}:{i}  …{S._clip(s, 200)}…")
    _p(f"docindex check: {len(dead) + len(fd)} dead pointers, {len(empty)} empty marks, {len(loose)} question lines not in the register")
    return 1 if (dead or fd or empty or loose) else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0] in ("-h", "--help", "help"):
        _p(__doc__); return 0
    cmd, rest = a[0], a[1:]
    if cmd == "--check":
        return cmd_check()
    if cmd == "sean":
        return cmd_sean(rest)
    if cmd == "mark":
        return cmd_mark(rest)
    if cmd == "lane" and rest:
        return cmd_lane(rest[0])
    if cmd == "probe" and rest:
        return cmd_probe(rest[0])
    if cmd == "losses":
        return cmd_losses(rest)
    if cmd == "waiting":
        return cmd_waiting(rest)
    if cmd == "switch" and rest:
        return cmd_switch(rest[0])
    if cmd == "dead":
        return cmd_dead(rest)
    if cmd == "toc" and rest:
        return cmd_toc(rest[0])
    _p(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:        # `... | head`: the reader left; that is not an error
        sys.stderr.close()
        sys.exit(0)
