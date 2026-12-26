"""`stale_default_text`: words that say the OPPOSITE of what a switch's own code returns (ROADMAP 2.649, Probe CO).

**The fault.** A landing flips its switch and rewrites ONE docstring; the comments in other files keep saying "built
OFF", "default OFF", "NOTHING READS THEM". ROADMAP 2.619 fixed 142 such lines on 2026-12-22 and five landings put about
45 back in two days. `flow_map.stale_flag_text` reads docstrings only, one pattern, and skips any switch whose predicate
reads two flags: it reported 0 while the tree held about 45.

**What this does (STAGED upkeep; it decides nothing about the music).**

1. FIND every `OMR_*` switch read under `tools/omr/staged` (AST, only to LOCATE the read: the flag's name, and the
   module-level function that holds it, or the helper that takes the name as a parameter).
2. FIND ITS DEFAULT BY CALLING THAT FUNCTION under a clean environment (no `OMR_*` set) -- never by reading the
   predicate's text. A predicate that reads two flags is called with the OTHER flags forced on, then this flag forced
   on and off, so the flag's own default is read without the other flag's. A switch whose function cannot be called
   (it needs arguments, is a method, returns a value rather than a yes/no) is listed as UNRESOLVED and counted, never
   skipped quietly.
3. READ every `#` comment, every docstring, every `docs/flags-2026-09.md` row and every ROADMAP status that names the
   switch. A statement that it is OFF ("built OFF", "default OFF", "OFF until landed", "unset = OFF", "nothing reads
   them") is a finding when the code says ON, and a statement that it is ON likewise when the code says OFF.
   A history note that says when it WAS off ("built OFF on 12-20, landed ON 12-23") is not a finding: the
   statement and its rescue words must stand in the SAME sentence (the probe had 7 false hits before it did).

**Never** a reader of the music, never a code path changed: this module reads text and calls the tree's own yes/no
functions. It is a DERIVED CHECK (`DERIVED_CHECK = True`, like `brakes.py`): it names switches in order to audit them and
reads none of them as a consumer.

    python3 -m tools.omr.staged.stale_default_text            # the findings, one per line
    python3 -m tools.omr.staged.stale_default_text --states   # every switch and the value its function returns

A true history line the same-sentence rule cannot tell from a false one is named in `ALLOW` below with its reason,
never by loosening the pattern.
"""
from __future__ import annotations

import ast
import contextlib
import functools
import importlib
import io
import os
import pathlib
import re
import sys
import tokenize
from typing import Dict, Iterator, List, Optional, Set, Tuple

DERIVED_CHECK = True

_HERE = pathlib.Path(__file__).resolve().parent          # tools/omr/staged
_ROOT = _HERE.parents[2]
_STAGED = _HERE
_FLAGS_DOC = _ROOT / "docs" / "flags-2026-09.md"
_ROADMAP = _ROOT / "ROADMAP.md"

_FLAG = re.compile(r"OMR_[A-Z0-9]+(?:_[A-Z0-9]+)*")

# --------------------------------------------------------------------------------------------------------------------
# The words. OFF claims, ON claims, and the words that turn a sentence into history.
# --------------------------------------------------------------------------------------------------------------------

#: a statement that the switch is OFF now. Upper-case OFF only (prose "switched off" is not a claim). "Nothing reads
#: it" is a claim about CONSUMERS, not about the default (a producer-only switch can be ON and read by nothing): that is
#: `flow_map`'s question, not this one's, so it is not read here.
_OFF = re.compile(
    r"\b(?:built|default(?:s)?|defaults? to|stays|stay|ships?|shipped|left|is|are|remains?|kept)[\s,:=(*`-]+(?:is |to |as )?\**`?OFF\b"
    r"|\(\s*OFF\s*\)|\bOFF\s+(?:by default|until|unless|for now|today)\b|\bunset\s*(?:=|is|means|reads|->|→)\s*OFF\b"
    r"|\bbuilt,?\s*OFF\b|\bOFF,?\s+not (?:merged|landed)\b",
)
#: a statement that the switch is ON now.
_ON = re.compile(
    r"\b(?:default(?:s)?|defaults? to|landed|now|is|are|stays|ships?|shipped|runs?)[\s,:=(*`-]+(?:is |to |as )?\**`?ON\b"
    r"|\bON\s+by default\b|\(\s*ON\s*\)|\bON\s+since\b|\bunset\s*(?:=|is|means|reads|->|→)\s*ON\b",
)
#: words that, in the SAME sentence as an OFF claim, say it is the past (the switch was off, then landed).
_PAST = re.compile(
    r"\blanded\s+(?:ON\b|20\d\d|\d\d-\d\d)|\bnow(?: default)?\s+ON\b|\bdefault\s+ON\b|\bON\s+by default\b|\bON\s+since\b|\bflipp?ed\b"
    r"|\bwas\s+(?:built\s+|default\s+)?OFF\b|\bformerly\b|\bused to\b|\bthen\s+ON\b|\bON\s+(?:on\s+)?20\d\d-\d\d-\d\d\b"
    r"|\bswitched ON\b|\bturned ON\b|\bretired\b|\bdeleted\b|\bwas\b.{0,40}\bOFF\b",
    re.I,
)
#: words that, in the SAME sentence as an ON claim, say it is the past (the switch was on, then went off).
_PAST_ON = re.compile(r"\bwas\s+(?:default\s+)?ON\b|\bformerly\b|\bused to\b|\bflipped (?:OFF|back)\b|\bturned OFF\b|\bswitched OFF\b|\bretired\b|\bdeleted\b", re.I)
#: a dated OFF claim is a history note ("BUILT OFF 2026-11-06") unless it is the whole of the statement.
_DATED = re.compile(r"\bOFF\b[^.;\n]{0,6}\b20\d\d-\d\d-\d\d\b|\b20\d\d-\d\d-\d\d\b[^.;\n]{0,12}\bOFF\b")

#: TRUE history or hypothetical lines the same-sentence rule cannot tell apart, by (file name, first 60 characters of the
#: unit's text) -> reason. Kept short on purpose: a line that belongs here is the exception, not a way to silence the check.
ALLOW: Dict[Tuple[str, str], str] = {}


# --------------------------------------------------------------------------------------------------------------------
# 1. Find every switch read.
# --------------------------------------------------------------------------------------------------------------------

_ENV_GETTERS = ("os.environ.get", "os.getenv", "environ.get")


def _py_files(root: pathlib.Path) -> List[pathlib.Path]:
    out = []
    for p in sorted(root.rglob("*.py")):
        if "__pycache__" in p.parts or "tests" in p.parts:
            continue
        out.append(p)
    return out


def _rel(p: pathlib.Path) -> str:
    try:
        return str(p.relative_to(_ROOT))
    except ValueError:                                           # a file outside the tree (a test's temporary copy)
        return str(p)


def _module_name(rel: str) -> str:
    return rel[:-3].replace("/", ".")


class Read:
    """One place a switch's name is read: `where` = file, `func` = the module-level function holding it (None at module
    level; a ``Class.method`` or nested name is kept as such and left unresolved), `helper_arg` = the parameter index
    when the function takes the switch's name as an argument and this read is one of its call sites."""

    def __init__(self, flag: str, rel: str, line: int, func: Optional[str], helper_arg: Optional[int] = None):
        self.flag, self.rel, self.line, self.func, self.helper_arg = flag, rel, line, func, helper_arg


def find_reads(files: Optional[List[pathlib.Path]] = None) -> List[Read]:
    """Every read of an `OMR_*` environment variable in the given files (default: all of `tools/omr/staged`)."""
    files = files if files is not None else _py_files(_STAGED)
    trees: Dict[str, ast.AST] = {}
    for f in files:
        try:
            trees[_rel(f)] = ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
    # module constants naming a switch: `_ENV = "OMR_X"`; resolved by the module first, then by name across modules
    local: Dict[str, Dict[str, str]] = {}
    glob: Dict[str, Set[str]] = {}
    for rel, tree in trees.items():
        local[rel] = {}
        for n in tree.body:
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str) \
                    and n.value.value.startswith("OMR_") and _FLAG.fullmatch(n.value.value):
                for tg in n.targets:
                    if isinstance(tg, ast.Name):
                        local[rel][tg.id] = n.value.value
                        glob.setdefault(tg.id, set()).add(n.value.value)

    # `from .. import stroke_owner as SO` -> {rel: {"SO": rel of stroke_owner.py}} (by module stem, when the stem is unique)
    stems: Dict[str, List[str]] = {}
    for rel in trees:
        stems.setdefault(pathlib.PurePosixPath(rel).stem, []).append(rel)
    alias: Dict[str, Dict[str, str]] = {}
    for rel, tree in trees.items():
        alias[rel] = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                base = pathlib.PurePosixPath(rel).parent
                for _ in range(max(n.level - 1, 0)):
                    base = base.parent
                for a in n.names:
                    cand = str(base / (n.module or "").replace(".", "/") / f"{a.name}.py") if n.level else ""
                    if cand in trees:
                        alias[rel][a.asname or a.name] = cand
                    elif not n.level and len(stems.get(a.name, [])) == 1:
                        alias[rel][a.asname or a.name] = stems[a.name][0]
            elif isinstance(n, ast.Import):
                for a in n.names:
                    stem = a.name.split(".")[-1]
                    if len(stems.get(stem, [])) == 1:
                        alias[rel][a.asname or stem] = stems[stem][0]

    def names_of(node: ast.AST, rel: str, params: List[str]) -> Tuple[List[str], Optional[int]]:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return ([node.value] if node.value.startswith("OMR_") else []), None
        if isinstance(node, ast.Name):
            if node.id in params:
                return [], params.index(node.id)
            if node.id in local[rel]:
                return [local[rel][node.id]], None
            return sorted(glob.get(node.id, ())), None
        if isinstance(node, ast.Attribute):
            # `SO.ENV`: the constant of the module the alias names; a bare attribute name shared by several modules
            # (`ENV`) is never guessed
            if isinstance(node.value, ast.Name):
                mod = alias.get(rel, {}).get(node.value.id)
                if mod and node.attr in local.get(mod, {}):
                    return [local[mod][node.attr]], None
                if mod:
                    return [], None
            found = sorted(glob.get(node.attr, ()))
            return (found if len(found) == 1 else []), None
        return [], None

    reads: List[Read] = []
    helpers: Dict[Tuple[str, str], Tuple[int, int]] = {}      # (rel, helper name) -> (param index, def line)
    for rel, tree in trees.items():
        parent: Dict[ast.AST, ast.AST] = {}
        for n in ast.walk(tree):
            for c in ast.iter_child_nodes(n):
                parent[c] = n

        def enclosing(n: ast.AST) -> Optional[str]:
            cur, path = n, []
            while cur in parent:
                cur = parent[cur]
                if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    path.append(cur.name)
                elif isinstance(cur, ast.ClassDef):
                    path.append(cur.name)
            return ".".join(reversed(path)) or None

        def params_of(n: ast.AST) -> List[str]:
            cur = n
            while cur in parent:
                cur = parent[cur]
                if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    a = cur.args
                    return [x.arg for x in a.posonlyargs + a.args]
            return []

        for n in ast.walk(tree):
            arg = None
            if isinstance(n, ast.Call) and ast.unparse(n.func) in _ENV_GETTERS and n.args:
                arg = n.args[0]
            elif isinstance(n, ast.Subscript) and ast.unparse(n.value) in ("os.environ", "environ"):
                arg = n.slice
            elif isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], (ast.In, ast.NotIn)) \
                    and ast.unparse(n.comparators[0]) in ("os.environ", "environ"):
                arg = n.left
            if arg is None:
                continue
            names, hp = names_of(arg, rel, params_of(n))
            fn = enclosing(n)
            if hp is not None and fn and "." not in fn:
                helpers[(rel, fn)] = (hp, 0)
                continue
            for nm in names:
                reads.append(Read(nm, rel, n.lineno, fn))
    # helper-mediated reads: `_on("OMR_X")` where `_on(name)` reads os.environ[name]
    for rel, tree in trees.items():
        mine = {h: v for (r, h), v in helpers.items() if r == rel}
        if not mine:
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                nm = n.func.id if isinstance(n.func, ast.Name) else (n.func.attr if isinstance(n.func, ast.Attribute) else None)
                if nm in mine and len(n.args) > mine[nm][0]:
                    a = n.args[mine[nm][0]]
                    vals, _hp = names_of(a, rel, [])
                    for v in vals:
                        reads.append(Read(v, rel, n.lineno, nm, helper_arg=mine[nm][0]))
    return reads


# --------------------------------------------------------------------------------------------------------------------
# 2. Find each default by CALLING the function, under a clean environment.
# --------------------------------------------------------------------------------------------------------------------

_UNSAFE_CALLS = {"open", "print", "system", "run", "Popen", "write", "write_text", "write_bytes", "mkdir", "remove", "unlink",
                 "rmtree", "dump", "makedirs", "main", "exit", "check_output", "check_call", "input"}


@contextlib.contextmanager
def _env(values: Dict[str, str]) -> Iterator[None]:
    """Run with every `OMR_*` removed and exactly `values` set; restore afterwards."""
    saved = {k: v for k, v in os.environ.items() if k.startswith("OMR_")}
    for k in saved:
        del os.environ[k]
    os.environ.update(values)
    try:
        yield
    finally:
        for k in [k for k in os.environ if k.startswith("OMR_")]:
            del os.environ[k]
        os.environ.update(saved)


def _clear_caches(fn) -> object:
    inner = getattr(fn, "__wrapped__", fn)
    return inner


class State:
    """`state` is 'ON' or 'OFF' where the function answered yes/no; otherwise 'UNRESOLVED' with `why`."""

    def __init__(self, flag: str, state: str, why: str = "", sites: Tuple[str, ...] = ()):
        self.flag, self.state, self.why, self.sites = flag, state, why, sites

    def __repr__(self) -> str:                                              # pragma: no cover
        return f"State({self.flag}, {self.state}, {self.why!r})"


def _function_node(rel: str, name: str) -> Optional[ast.FunctionDef]:
    tree = ast.parse((_ROOT / rel).read_text(encoding="utf-8"))
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n
    return None


def _callable_without_args(node: ast.FunctionDef, helper_arg: Optional[int]) -> Optional[str]:
    """None when the function can be called with no arguments (or only the switch's name); else the reason it cannot."""
    a = node.args
    pos = a.posonlyargs + a.args
    required = len(pos) - len(a.defaults)
    need = 1 if helper_arg is not None else 0
    if required > need:
        return f"needs {required} arguments"
    if any(d is None for d in a.kw_defaults):
        return "needs keyword arguments"
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            nm = n.func.id if isinstance(n.func, ast.Name) else (n.func.attr if isinstance(n.func, ast.Attribute) else "")
            if nm in _UNSAFE_CALLS:
                return f"calls {nm}() (not called)"
    return None


def _call(rel: str, fname: str, flag: str, helper_arg: Optional[int], values: Dict[str, str]):
    mod = importlib.import_module(_module_name(rel))
    fn = _clear_caches(getattr(mod, fname))
    with _env(values):
        return fn(flag) if helper_arg is not None else fn()


def resolve(reads: Optional[List[Read]] = None) -> Dict[str, State]:
    """For every switch, ON/OFF as its own function returns it under a clean environment, or UNRESOLVED with the reason.

    A switch read in several functions that disagree is UNRESOLVED ('sites disagree'): there is no one default to
    compare a sentence with."""
    reads = reads if reads is not None else find_reads()
    by_site: Dict[Tuple[str, Optional[str], Optional[int]], List[Read]] = {}
    for r in reads:
        by_site.setdefault((r.rel, r.func, r.helper_arg), []).append(r)
    flags_in: Dict[Tuple[str, Optional[str], Optional[int]], Set[str]] = {k: {r.flag for r in v} for k, v in by_site.items()}
    per_flag: Dict[str, List[Tuple[str, str]]] = {}                                    # flag -> [(site label, ON/OFF/why)]
    for (rel, func, harg), rs in sorted(by_site.items(), key=lambda kv: (kv[0][0], str(kv[0][1]), kv[0][2] or 0)):
        label = f"{rel}:{func or '<module>'}"
        for flag in sorted({r.flag for r in rs}):
            if func is None:
                per_flag.setdefault(flag, []).append((label, "module-level read"))
                continue
            if "." in func:
                per_flag.setdefault(flag, []).append((label, "a method or nested function"))
                continue
            node = _function_node(rel, func)
            if node is None:
                per_flag.setdefault(flag, []).append((label, "function not found"))
                continue
            why = _callable_without_args(node, harg)
            if why:
                per_flag.setdefault(flag, []).append((label, why))
                continue
            others = {f: "1" for f in flags_in[(rel, func, harg)] if f != flag} if harg is None else {}
            try:
                u = _call(rel, func, flag, harg, {})
                if not isinstance(u, bool):
                    per_flag.setdefault(flag, []).append((label, f"returns a value, not a yes/no ({type(u).__name__})"))
                    continue
                state = "ON" if u else "OFF"
                if True:
                    a_on = _call(rel, func, flag, harg, {**others, flag: "1"})
                    a_off = _call(rel, func, flag, harg, {**others, flag: "0"})
                    if a_on != a_off:
                        a_unset = _call(rel, func, flag, harg, dict(others))
                        state = "ON" if a_unset == a_on else "OFF"
                per_flag.setdefault(flag, []).append((label, state))
            except BaseException as e:                                                    # noqa: BLE001
                per_flag.setdefault(flag, []).append((label, f"error {type(e).__name__}"))
    out: Dict[str, State] = {}
    for flag, lst in per_flag.items():
        sites = tuple(label for label, _ in lst)
        answered = {s for _, s in lst if s in ("ON", "OFF")}
        if len(answered) == 1 and len(lst) == sum(1 for _, s in lst if s in ("ON", "OFF")):
            out[flag] = State(flag, answered.pop(), sites=sites)
        elif len(answered) == 1:
            # some sites answered, others could not be called: the answered ones carry the default
            out[flag] = State(flag, answered.pop(), why="(other sites not callable: " + "; ".join(s for _, s in lst if s not in ("ON", "OFF")) + ")", sites=sites)
        elif len(answered) > 1:
            out[flag] = State(flag, "UNRESOLVED", "sites disagree: " + "; ".join(f"{l} {s}" for l, s in lst), sites)
        else:
            out[flag] = State(flag, "UNRESOLVED", "; ".join(sorted({s for _, s in lst})), sites)
    return out


@functools.lru_cache(maxsize=1)
def states() -> Dict[str, State]:
    """`resolve()` once per process (it imports and calls about 330 functions)."""
    return resolve()


# --------------------------------------------------------------------------------------------------------------------
# 3. Read every statement that names a switch.
# --------------------------------------------------------------------------------------------------------------------

class Finding:
    def __init__(self, where: str, line: int, flag: str, says: str, code: str, text: str):
        self.where, self.line, self.flag, self.says, self.code, self.text = where, line, flag, says, code, text

    def key(self) -> Tuple[str, int, str]:
        return (self.where, self.line, self.flag)

    def render(self) -> str:
        return f"{self.where}:{self.line}  {self.flag}: says {self.says}, the code returns {self.code}  | {self.text[:140]}"


def _sentences(text: str) -> List[Tuple[int, int]]:
    """(start, end) offsets of the sentences of a paragraph. A sentence ends at '. ', '; ' or a blank line; the dots in
    'ROADMAP 2.623' and in 'x.py' never end one."""
    spans, start = [], 0
    for m in re.finditer(r"(?<=[.;!?])\s+(?=[A-Z`(*\[#\"'])|\n\s*\n", text):
        spans.append((start, m.start()))
        start = m.end()
    spans.append((start, len(text)))
    return spans


class Claim:
    """One statement of ON or OFF about one switch inside a paragraph. `history` = the same sentence, near the claim, says it
    is the past (landed, was off, dated)."""

    def __init__(self, offset: int, flag: str, says: str, sentence: str, history: bool):
        self.offset, self.flag, self.says, self.sentence, self.history = offset, flag, says, sentence, history


def claims(text: str, state_of: Dict[str, State], lead: Tuple[str, ...] = (), trail: Tuple[str, ...] = ()) -> List[Claim]:
    """Every OFF / ON statement in ONE paragraph of text (a comment block, a docstring paragraph, a table cell) about a
    switch whose state is known.

    A claim belongs to the NEAREST switch name before it in the paragraph (else the nearest after it, in its own
    sentence; else, for a comment, the switch named on the code line it trails (`lead`) or on the code line right below
    it (`trail`))."""
    names = [(-1, n) for n in lead] + [(m.start(), m.group(0)) for m in _FLAG.finditer(text)]
    sents = _sentences(text)

    def span_of(pos: int) -> Tuple[int, int]:
        for a, b in sents:
            if a <= pos <= b:
                return a, b
        return 0, len(text)

    out: List[Claim] = []
    for rx, says, past in ((_OFF, "OFF", _PAST), (_ON, "ON", _PAST_ON)):
        for m in rx.finditer(text):
            a, b = span_of(m.start())
            before = [n for n in names if n[0] < m.start()]
            if before:
                flag = before[-1][1]
            else:
                after = [n for n in names if n[0] > m.start() and n[0] - m.start() < 200 and a <= n[0] <= b]
                if after:
                    flag = after[0][1]
                elif len(trail) == 1:
                    flag = trail[0]
                else:
                    continue
            st = state_of.get(flag)
            if st is None or st.state not in ("ON", "OFF"):
                continue
            near = text[max(a, m.start() - 140): min(b, m.end() + 140)]
            history = bool(past.search(near)) or (says == "OFF" and bool(_DATED.search(near)) and not re.search(r"\bnot (?:merged|landed)\b", near))
            out.append(Claim(m.start(), flag, says, " ".join(text[a:b].split()), history))
    return out


def judge_unit(text: str, state_of: Dict[str, State], lead: Tuple[str, ...] = (), trail: Tuple[str, ...] = ()
               ) -> List[Tuple[int, str, str, str]]:
    """The findings in ONE paragraph: (offset of the claim, flag, says, the claim's sentence) for every claim that
    says the opposite of the switch's state and is not history (no word in the SAME sentence, near the claim, makes it the past)."""
    return [(c.offset, c.flag, c.says, c.sentence) for c in claims(text, state_of, lead, trail)
            if c.says != state_of[c.flag].state and not c.history]


def _comment_units(src: str) -> List[Tuple[int, str, Tuple[str, ...], Tuple[str, ...]]]:
    """(first line, text, switches on the code line it trails, switches on the code line below it) of every comment
    block: consecutive standalone `#` lines are one unit; a trailing comment on a code line is its own."""
    units: List[Tuple[int, str, Tuple[str, ...], Tuple[str, ...]]] = []
    lines = src.splitlines()
    try:
        toks = [t for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type == tokenize.COMMENT]
    except (tokenize.TokenError, IndentationError):
        return units

    def code_below(last_line: int) -> Tuple[str, ...]:
        i = last_line                                             # 0-based index of the line after `last_line`
        while i < len(lines) and (not lines[i].strip() or lines[i].strip().startswith("#")):
            i += 1
        return tuple(sorted(set(_FLAG.findall(lines[i])))) if i < len(lines) else ()

    cur_line, cur, last = 0, [], -2
    for t in toks:
        standalone = t.line.strip().startswith("#")
        body = t.string.lstrip("#").strip()
        if standalone and t.start[0] == last + 1 and cur:
            cur.append(body)
            last = t.start[0]
            continue
        if cur:
            units.append((cur_line, "\n".join(cur), (), code_below(last)))
            cur = []
        if standalone:
            cur, cur_line, last = [body], t.start[0], t.start[0]
        else:
            lead = tuple(sorted(set(_FLAG.findall(t.line[: t.start[1]]))))
            units.append((t.start[0], body, lead, ()))
            last = -2
    if cur:
        units.append((cur_line, "\n".join(cur), (), code_below(last)))
    return units


def _docstring_units(src: str) -> List[Tuple[int, str, Tuple[str, ...], Tuple[str, ...]]]:
    units: List[Tuple[int, str, Tuple[str, ...], Tuple[str, ...]]] = []
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return units
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) \
                and isinstance(n.body[0].value.value, str):
            s = n.body[0].value.value
            base = n.body[0].lineno
            off = 0
            for para in re.split(r"\n\s*\n", s):
                i = s.find(para, off)
                units.append((base + s.count("\n", 0, i), para, (), ()))
                off = i + len(para)
    return units


def scan_python(files: Optional[List[pathlib.Path]] = None, state_of: Optional[Dict[str, State]] = None) -> List[Finding]:
    state_of = state_of if state_of is not None else states()
    out: List[Finding] = []
    for f in (files if files is not None else _py_files(_STAGED)):
        rel = _rel(f)
        try:
            src = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for kind, units in (("comment", _comment_units(src)), ("docstring", _docstring_units(src))):
            for line, text, lead, trail in units:
                for off, flag, says, sent in judge_unit(text, state_of, lead, trail):
                    if (f.name, " ".join(text.split())[:60]) in ALLOW:
                        continue
                    out.append(Finding(rel, line + text.count("\n", 0, off), flag, says, state_of[flag].state, sent))
    return out


def _cells(line: str) -> List[str]:
    return [c.strip() for c in line.strip().strip("|").split(" | ")]


_LEAD = re.compile(r"^(?:(?:default|1|`1`)\s*\(?\s*)*(ON|OFF)\b", re.I)


def scan_flags_doc(path: Optional[pathlib.Path] = None, state_of: Optional[Dict[str, State]] = None) -> List[Finding]:
    """One row of `docs/flags-2026-09.md`: its status cell's FIRST word (ON / OFF, after 'default' or '1') against the code.
    'was ON', 'retired', 'unset' rows say nothing about now and are not read."""
    path = path or _FLAGS_DOC
    state_of = state_of if state_of is not None else states()
    out: List[Finding] = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"\|\s*`?(OMR_[A-Z0-9_]+)`?\s*\|\s*(.*?)\s*\|", line)
        if not m:
            continue
        st = state_of.get(m.group(1))
        lead = _LEAD.match(re.sub(r"[`*]", "", m.group(2)))
        if not lead or st is None or st.state not in ("ON", "OFF"):
            continue
        says = lead.group(1).upper()
        if says != st.state:
            out.append(Finding(_rel(path), i, m.group(1), says, st.state, m.group(2)))
    return out


#: a ROADMAP status that says, anywhere in the cell, that the work landed ON: it settles the cell for a switch the code runs ON
#: (the cell is newest-first history; the one thing it must not leave standing is "built OFF" with no later word at all).
_SETTLED_ON = re.compile(r"LANDED ON|landed ON|\bdefault ON\b|\bnow ON\b|\bON by default\b|\bON since\b|\bCORRECTION\b", re.I)


def scan_roadmap(path: Optional[pathlib.Path] = None, state_of: Optional[Dict[str, State]] = None) -> List[Finding]:
    """A ROADMAP row's STATUS (its last cell). The row is history, written newest first and never rewritten, so it is a
    finding only where its status says a switch is OFF (or ON) with NO statement anywhere that agrees with the code:
    no sentence in the status that says the same as the code about that switch, and for a switch the code runs ON no
    'LANDED ON' / 'default ON' / 'CORRECTION' word anywhere in the row. A bold correction note appended to the row ('**CORRECTION ...: `OMR_X` is ON
    since ...**') therefore settles it without a line of history being rewritten."""
    path = path or _ROADMAP
    state_of = state_of if state_of is not None else states()
    out: List[Finding] = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not re.match(r"\|\s*\d+\.\d+[a-z0-9]*\s*\|", line):
            continue
        cells = _cells(line)
        if len(cells) < 3:
            continue
        status = cells[-1]
        allc = claims(status, state_of)
        by_flag: Dict[str, List[Claim]] = {}
        for c in allc:
            by_flag.setdefault(c.flag, []).append(c)
        for flag, cs in by_flag.items():
            code = state_of[flag].state
            if any(c.says == code for c in cs):
                continue
            if code == "ON" and _SETTLED_ON.search(line):
                continue
            bad = [c for c in cs if c.says != code and not c.history]
            if bad:
                out.append(Finding(_rel(path), i, flag, bad[-1].says, code, bad[-1].sentence))
    return out


# --------------------------------------------------------------------------------------------------------------------
# The whole check.
# --------------------------------------------------------------------------------------------------------------------

def check(state_of: Optional[Dict[str, State]] = None) -> Tuple[List[Finding], List[State], int]:
    """(findings, the switches it could not resolve, how many switches it resolved)."""
    state_of = state_of if state_of is not None else states()
    findings = scan_python(state_of=state_of) + scan_flags_doc(state_of=state_of) + scan_roadmap(state_of=state_of)
    seen, uniq = set(), []
    for f in findings:
        if f.key() not in seen:
            seen.add(f.key())
            uniq.append(f)
    unresolved = sorted((s for s in state_of.values() if s.state == "UNRESOLVED"), key=lambda s: s.flag)
    return uniq, unresolved, len(state_of) - len(unresolved)


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    st = states()
    if "--states" in argv:
        for k in sorted(st):
            print(f"{k}\t{st[k].state}\t{st[k].why}")
        return 0
    findings, unresolved, resolved = check(st)
    for f in sorted(findings, key=lambda f: (f.where, f.line)):
        print(f.render())
    print(f"{len(findings)} stale lines; {resolved} switches resolved by calling their function, {len(unresolved)} UNRESOLVED")
    if "-v" in argv:
        for s in unresolved:
            print(f"  unresolved {s.flag}: {s.why}")
    return 1 if findings else 0


if __name__ == "__main__":                                                                  # pragma: no cover
    sys.exit(main())
