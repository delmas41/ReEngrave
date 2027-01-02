"""Which test files cover a change (ROADMAP 2.771).

    python3 -m tools.omr.tests.covering [--base origin/main] [--files a.py b.py] [--run] [--workers 2]

A landing runs the tests this picks; the whole suite runs overnight
(`tools/omr/tests/nightly.sh`). Nothing here imports the code it reads: the
graph is built with `ast` from the files.

What is selected:
  (a) every test file that REACHES a changed top-level name (function, class,
      constant, module-level statement) through the repo's own references,
      transitively. The unit is the NAME, not the module: the staged package
      imports itself in one loop, so "imports a module that imports it" picks
      three quarters of the suite for any change;
  (b) every test file that names a changed switch (`OMR_...`), function,
      module or data file;
  (c) always, the tests of tree-wide facts (registries, flags, docs, order
      guards): any test file that scans the source tree or the documents;
  (d) "run the whole fast tier" (exit 3) when the selection passes
      `HUB_SHARE` of the test files, or the change is to the test harness.

The limit, stated: a static graph cannot see a call made through a value built
at run time (a name assembled from strings, a subprocess given a path). Rules
(b) and (c) catch the common cases; the nightly run catches the rest.
"""
from __future__ import annotations

import argparse
import ast
import collections
import json
import os
import pathlib
import re
import subprocess
import sys
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[3]
CODE_DIRS = ("tools", "backend", "benchmarks")
HUB_SHARE = 0.60
EXIT_RUN_EVERYTHING = 3
#: (c) also: a function that walks the repo's own code or documents. A test that
#: names one, or a caller of it in its module, tests a tree-wide fact
#: (`stale_default_text.states`)
SCANNER = re.compile(r"glob\(\s*f?['\"][^'\"]*\*\.(?:py|md)['\"]")
#: a change here changes how every test is collected or run
HARNESS = ("pytest.ini", "conftest.py", "tools/omr/tests/conftest.py")
#: (c): what a test of a tree-wide fact looks like
GLOBAL_PATTERN = re.compile(
    r"\.rglob\(|\.glob\(\s*f?['\"]\*\*|getsource\(|ast\.parse\(|\bstaged\.check\b"
    r"|\bstaged\s+import\s+\(?[^\n]*\b(check|inventory|wiring|reach|capture|flow_map)\b"
    r"|\bstaged\.(inventory|wiring|reach|capture|flow_map)\b|tools\.docindex|tools\s+import\s+docindex"
    r"|CLAUDE\.md|['\"]docs['\"/]|flags-2026|data-flow|ink-rules|ink_rules")
#: documents and ledgers: covered by (c), never by a name match
PROSE = re.compile(r"(\.md|\.png|\.jpg|\.txt)$|^(ROADMAP|version_memory)")
BODY = "<body>"
ALL = "*module"
DOTTED = re.compile(r"^(?:tools|backend|benchmarks)(?:\.[A-Za-z_]\w*)+$")
SWITCH = re.compile(r"\bOMR_[A-Z0-9_]+\b")
Node = Tuple[str, str]


def git(*args: str, root: pathlib.Path = ROOT, check: bool = True) -> str:
    return subprocess.run(["git", "-C", str(root), *args], check=check, capture_output=True,
                          text=True, errors="replace").stdout


# --------------------------------------------------------------- the tree

def read_tree(root: pathlib.Path, ref: Optional[str] = None) -> Dict[str, str]:
    """{repo path: source} of every code file: the working tree, or commit `ref`."""
    if ref is None:
        out = {}
        for d in CODE_DIRS:
            for p in (root / d).rglob("*.py"):
                if "node_modules" in p.parts or not p.is_file():
                    continue
                out[p.relative_to(root).as_posix()] = p.read_text(errors="replace")
        return out
    names, shas = [], []
    for line in git("ls-tree", "-r", ref, "--", *CODE_DIRS, root=root).splitlines():
        meta, path = line.split("\t", 1)
        if path.endswith(".py") and meta.split()[1] == "blob" and not meta.startswith("120000"):
            names.append(path)
            shas.append(meta.split()[2])
    raw = subprocess.run(["git", "-C", str(root), "cat-file", "--batch"], check=True,
                         input="".join(s + "\n" for s in shas).encode(), capture_output=True).stdout
    out, at = {}, 0
    for name in names:
        end = raw.index(b"\n", at)
        size = int(raw[at:end].split()[2])
        out[name] = raw[end + 1:end + 1 + size].decode("utf-8", "replace")
        at = end + 2 + size
    return out


def module_name(path: str) -> str:
    m = path[:-3].replace("/", ".")
    return m[:-9] if m.endswith(".__init__") else m


def is_test(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    return "/tests/" in path and name.startswith("test_") and name.endswith(".py")


def _targets(stmt: ast.stmt) -> List[str]:
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [stmt.name]
    if isinstance(stmt, (ast.Assign, ast.AnnAssign)):
        tg = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
        return [t.id for t in tg if isinstance(t, ast.Name)]
    return []


def _namespace(stmt: ast.stmt) -> List[str]:
    """The constants of a class that is only a namespace of constants (`record.Q`,
    `ABSTAIN`): each is its own name, "Q.X", or adding one quantity would select
    every test that reads any. [] for an ordinary class."""
    if not isinstance(stmt, ast.ClassDef) or stmt.bases or stmt.decorator_list:
        return []
    out = []
    for i, s in enumerate(stmt.body):
        if i == 0 and isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant):
            continue
        if not (isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name)):
            return []
        out.append(s.targets[0].id)
    return out


def _is_main_guard(stmt: ast.stmt) -> bool:
    return isinstance(stmt, ast.If) and "__name__" in ast.dump(stmt.test)


class Graph:
    """Name-level reference graph. A node is (module, top-level name)."""

    def __init__(self, sources: Dict[str, str]):
        self.sources = sources
        self.path = {module_name(p): p for p in sources}
        self.trees: Dict[str, ast.Module] = {}
        self.unparsed: List[str] = []
        for m, p in self.path.items():
            try:
                self.trees[m] = ast.parse(sources[p])
            except (SyntaxError, ValueError):
                self.unparsed.append(p)
                self.trees[m] = ast.Module(body=[], type_ignores=[])
        self.names = {m: {n for s in t.body for n in _targets(s)} for m, t in self.trees.items()}
        self.spaces: Dict[Node, List[str]] = {
            (m, s.name): _namespace(s) for m, t in self.trees.items() for s in t.body if _namespace(s)}
        for (m, cls), attrs in self.spaces.items():
            self.names[m] |= {f"{cls}.{a}" for a in attrs}
        self.top_alias = {
            m: self._aliases([s for s in t.body if not isinstance(
                s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))], m)
            for m, t in self.trees.items()}
        self.edges: Dict[Node, Set[Node]] = collections.defaultdict(set)
        self.strings: Dict[Node, List[str]] = collections.defaultdict(list)
        for m in self.trees:
            if is_test(self.path[m]):
                self._add_test(m)
            else:
                self._add_module(m)
        # a whole-module reference means every name in it
        for m, ns in self.names.items():
            self.edges[(m, ALL)] |= {(m, n) for n in ns} | {(m, BODY)}

    def _aliases(self, stmts: Iterable[ast.AST], m: str) -> Dict[str, Tuple[str, ...]]:
        out: Dict[str, Tuple[str, ...]] = {}
        for s in stmts:
            for x in ast.walk(s):
                if isinstance(x, ast.Import):
                    for a in x.names:
                        top = a.name.split(".")[0]
                        out[a.asname or top] = ("M", a.name if a.asname else top)
                elif isinstance(x, ast.ImportFrom):
                    base = x.module or ""
                    if x.level:
                        parts = self.path[m][:-3].split("/")[:-1]
                        parts = parts[:len(parts) - (x.level - 1)]
                        base = ".".join(parts + ([base] if base else []))
                    for a in x.names:
                        if a.name == "*":
                            out["*" + base] = ("M", base)
                            continue
                        sub = base + "." + a.name
                        out[a.asname or a.name] = ("M", sub) if sub in self.path else ("S", base, a.name)
        return out

    def resolve(self, module: str, name: str, seen: Tuple[Node, ...] = ()) -> Optional[Node]:
        if module not in self.path:
            return None
        if name in self.names[module]:
            return (module, name)
        again = self.top_alias[module].get(name)
        if again and (module, name) not in seen:
            if again[0] == "S":
                return self.resolve(again[1], again[2], seen + ((module, name),))
            return (again[1], ALL) if again[1] in self.path else None
        return (module, BODY)

    def refs(self, stmts: Iterable[ast.AST], m: str, alias: Dict[str, Tuple[str, ...]]) -> Set[Node]:
        out: Set[Node] = set()
        skip: Set[int] = set()
        for s in stmts:
            for x in ast.walk(s):
                if id(x) in skip:
                    continue
                if isinstance(x, ast.Attribute):
                    chain, y = [], x
                    while isinstance(y, ast.Attribute):
                        chain.append(y.attr)
                        y = y.value
                    if isinstance(y, ast.Name) and alias.get(y.id, ("",))[0] == "M":
                        cur, chain, i = alias[y.id][1], chain[::-1], 0
                        while i < len(chain) and cur + "." + chain[i] in self.path:
                            cur += "." + chain[i]
                            i += 1
                        z: ast.AST = x
                        while isinstance(z, ast.Attribute):
                            z = z.value
                            skip.add(id(z))
                        if i < len(chain):
                            r = self.resolve(cur, chain[i])
                            if r:
                                out.add(self._member(r, chain[i + 1:]))
                        elif cur in self.path:
                            out.add((cur, ALL))
                    elif isinstance(y, ast.Name):
                        # Q.X, where Q is a name imported or defined here
                        a = alias.get(y.id)
                        r = self.resolve(a[1], a[2]) if a and a[0] == "S" else \
                            (m, y.id) if not a and y.id in self.names.get(m, ()) else None
                        if r in self.spaces:
                            z = x
                            while isinstance(z, ast.Attribute):
                                z = z.value
                                skip.add(id(z))
                            out.add(self._member(r, chain[::-1]))
                elif isinstance(x, ast.Name):
                    a = alias.get(x.id)
                    if a:
                        if a[0] == "S":
                            r = self.resolve(a[1], a[2])
                            if r:
                                out.add(r)
                        elif a[1] in self.path:
                            out.add((a[1], ALL))
                    elif x.id in self.names.get(m, ()):
                        out.add((m, x.id))
                elif isinstance(x, ast.Constant) and isinstance(x.value, str) and DOTTED.match(x.value):
                    # importlib, monkeypatch("tools.x.f"), `python -m tools.x`
                    if x.value in self.path:
                        out.add((x.value, ALL))
                    else:
                        head, _, last = x.value.rpartition(".")
                        r = self.resolve(head, last)
                        if r:
                            out.add(r)
        return out

    def _member(self, node: Node, rest: List[str]) -> Node:
        if rest and rest[0] in self.spaces.get(node, ()):
            return (node[0], f"{node[1]}.{rest[0]}")
        return node

    def _containers(self, tgt: Node) -> Set[Node]:
        """The registries a decorator writes to (module constants it names)."""
        m, n = tgt
        out = set()
        for s in self.trees[m].body:
            if n in _targets(s):
                for x in ast.walk(s):
                    if isinstance(x, ast.Name) and x.id != n and x.id in self.names[m] \
                            and x.id.lstrip("_").isupper():
                        out.add((m, x.id))
        return out or {tgt}

    def _add_module(self, m: str) -> None:
        for s in self.trees[m].body:
            if isinstance(s, (ast.Import, ast.ImportFrom)) or _is_main_guard(s):
                continue
            alias = dict(self.top_alias[m])
            alias.update(self._aliases([s], m))
            if isinstance(s, ast.ClassDef) and (m, s.name) in self.spaces:
                for a in s.body:
                    if isinstance(a, ast.Assign):
                        node = (m, f"{s.name}.{a.targets[0].id}")
                        self.edges[node] |= self.refs([a.value], m, alias) | {(m, BODY)}
                        self.strings[node] += [x.value for x in ast.walk(a.value)
                                               if isinstance(x, ast.Constant) and isinstance(x.value, str)]
                        # a bare reference to the class means every member
                        self.edges[(m, s.name)].add(node)
                continue
            targets = _targets(s)
            nodes = [(m, n) for n in targets] or [(m, BODY)]
            found = self.refs([s], m, alias)
            text = [x.value for x in ast.walk(s) if isinstance(x, ast.Constant) and isinstance(x.value, str)]
            for node in nodes:
                self.edges[node] |= found
                self.strings[node] += text
                if node[1] != BODY:
                    self.edges[node].add((m, BODY))
            for d in getattr(s, "decorator_list", []):
                f = d.func if isinstance(d, ast.Call) else d
                for tgt in self.refs([f], m, alias):
                    if tgt[0] in self.path and tgt[1] not in (ALL, BODY):
                        for c in self._containers(tgt):
                            for node in nodes:
                                self.edges[c].add(node)

    def _add_test(self, m: str) -> None:
        tree = self.trees[m]
        alias = self._aliases([tree], m)
        self.edges[(m, BODY)] |= self.refs(tree.body, m, alias)
        for n in self.names[m]:
            self.edges[(m, n)].add((m, BODY))

    def reaching(self, seeds: Iterable[Node]) -> Dict[str, Node]:
        """{test path: the seed it reaches}."""
        back: Dict[Node, Set[Node]] = collections.defaultdict(set)
        for a, bs in self.edges.items():
            for b in bs:
                back[b].add(a)
        why: Dict[Node, Node] = {s: s for s in seeds}
        todo = collections.deque(why)
        while todo:
            x = todo.popleft()
            for y in back.get(x, ()):
                if y not in why:
                    why[y] = why[x]
                    todo.append(y)
        out: Dict[str, Node] = {}
        for node, seed in why.items():
            p = self.path.get(node[0])
            if p and is_test(p):
                out.setdefault(p, seed)
        return out


# --------------------------------------------------------------- the change

def _strip_docstrings(node: ast.AST) -> str:
    for x in ast.walk(node):
        body = getattr(x, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) \
                and isinstance(getattr(body[0], "value", None), ast.Constant) \
                and isinstance(body[0].value.value, str):
            x.body = body[1:] or [ast.Pass()]
    return ast.dump(node)


def symbols(source: str) -> Dict[str, str]:
    """{top-level name: its code}; docstrings, comments and imports do not count."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return {BODY: source}
    out: Dict[str, str] = collections.defaultdict(str)
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant):
        tree.body = tree.body[1:]
    for s in tree.body:
        if isinstance(s, (ast.Import, ast.ImportFrom)) or _is_main_guard(s):
            continue
        if _namespace(s):
            for a in s.body:
                if isinstance(a, ast.Assign):
                    out[f"{s.name}.{a.targets[0].id}"] += ast.dump(a)
            continue
        for n in _targets(s) or [BODY]:
            out[n] += _strip_docstrings(s)
    return dict(out)


def changed_files(root: pathlib.Path, base: str, head: Optional[str]) -> List[str]:
    mb = git("merge-base", base, head or "HEAD", root=root).strip()
    names = git("diff", "--name-only", "--no-renames", mb, *([head] if head else []), root=root).split()
    if head is None:
        names += git("ls-files", "--others", "--exclude-standard", root=root).split()
    return sorted(set(names))


def old_source(root: pathlib.Path, ref: str, path: str) -> str:
    return git("show", f"{ref}:{path}", root=root, check=False)


def _word(words: Dict[str, str], name: str, f: str) -> None:
    """(b): a name distinctive enough to search test text for."""
    if len(name) >= 8 and "_" in name.strip("_") and name != BODY:
        words[name] = f


def code_only(source: str) -> str:
    """The code with comments and docstrings gone: a test that only MENTIONS
    CLAUDE.md in its docstring reads no tree-wide fact."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return source
    for x in ast.walk(tree):
        body = getattr(x, "body", None)
        if isinstance(body, list):
            x.body = [s for s in body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                                              and isinstance(s.value.value, str))] or [ast.Pass()]
    return ast.unparse(tree)


def scanning_names(graph: "Graph") -> Set[Node]:
    """The tree-walking functions and everything in their own module that calls them."""
    out: Set[Node] = set()
    for m, path in graph.path.items():
        if is_test(path) or not SCANNER.search(graph.sources[path]):
            continue
        found = {(m, t) for s in graph.trees[m].body
                 if _targets(s) and SCANNER.search(ast.unparse(s))
                 for t in _targets(s)}
        while True:
            more = {a for a, bs in graph.edges.items() if a[0] == m and a[1] not in (ALL, BODY)
                    and a not in found and bs & found}
            if not more:
                break
            found |= more
        out |= found
    return out


def select(root: pathlib.Path = ROOT, base: str = "origin/main", head: Optional[str] = None,
           files: Optional[List[str]] = None, sources: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """The selection for a change. With `files`, every name in them is changed."""
    sources = read_tree(root, head) if sources is None else sources
    graph = Graph(sources)
    mb = None
    switches: Set[str] = set()
    if files is None:
        files = changed_files(root, base, head)
        mb = git("merge-base", base, head or "HEAD", root=root).strip()
        patch = git("diff", "-U0", mb, *([head] if head else []), "--", "*.py", "*.sh", root=root)
        for line in patch.splitlines():
            if line[:1] in "+-" and line[:3] not in ("+++", "---"):
                switches |= set(SWITCH.findall(line))

    tests = sorted(p for p in sources if is_test(p))
    seeds: Set[Node] = set()
    picked: Dict[str, str] = {}
    words: Dict[str, str] = {}
    everything: List[str] = []

    for f in files:
        if f in HARNESS:
            everything.append(f"{f} changes how every test runs")
        if f.endswith(".py") and f.split("/")[0] in CODE_DIRS:
            m = module_name(f)
            new = sources.get(f)
            if is_test(f):
                if new is not None:
                    picked[f] = "changed"
                continue
            if new is None:                      # deleted
                _word(words, m.rsplit(".", 1)[-1], f)
                continue
            before = old_source(root, mb, f) if mb else ""
            a, b = symbols(before) if before else {}, symbols(new)
            changed = {n for n in set(a) | set(b) if a.get(n) != b.get(n)}
            if mb is None:
                changed = set(b) | {BODY}
            if not before and mb is not None:
                _word(words, m.rsplit(".", 1)[-1], f)
            for n in changed:
                seeds.add((m, n))
                _word(words, n.rsplit(".", 1)[-1], f)
        elif f.startswith(CODE_DIRS) and not PROSE.search(f):
            leaf = f.rsplit("/", 1)[-1]
            words[leaf] = f
            for node, text in graph.strings.items():
                if any(leaf in s for s in text):
                    seeds.add(node)

    for t, seed in graph.reaching(seeds).items():
        picked.setdefault(t, f"reaches {seed[0].rsplit('.', 1)[-1]}.{seed[1]}")
    wanted = set(words) | switches
    if wanted:
        pat = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(sorted(map(re.escape, wanted), key=len, reverse=True))
                         + r")(?![A-Za-z0-9_])")
        for t in tests:
            hit = pat.search(sources[t])
            if hit:
                picked.setdefault(t, f"names {hit.group(1)}")
    by_change = len(picked)
    scanners = scanning_names(graph)
    for t in tests:
        named = graph.edges.get((module_name(t), BODY), set())
        if named & scanners or (GLOBAL_PATTERN.search(sources[t]) and GLOBAL_PATTERN.search(code_only(sources[t]))):
            picked.setdefault(t, "tree-wide fact")

    share = len(picked) / max(len(tests), 1)
    if share > HUB_SHARE:
        everything.append(f"{len(picked)} of {len(tests)} test files ({share:.0%}, limit {HUB_SHARE:.0%}) are selected")
    return dict(files=files, tests=picked, all_tests=len(tests), by_change=by_change, share=share,
                everything=everything, switches=sorted(switches), unparsed=graph.unparsed)


# --------------------------------------------------------------- time, run

def nightly_dir(root: pathlib.Path = ROOT) -> pathlib.Path:
    """`library/_nightly-suite` of the MAIN checkout (a worktree has no library)."""
    env = os.environ.get("NIGHTLY_SUITE_DIR")
    if env:
        return pathlib.Path(env)
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir", root=root).strip()
    return pathlib.Path(common).parent / "library" / "_nightly-suite"


def timing_table(root: pathlib.Path = ROOT) -> Tuple[Dict[str, float], str]:
    """{test file: seconds of one worker}: the last nightly run over the old committed table."""
    table: Dict[str, float] = {}
    labels = []
    for path, label in ((root / "tools/omr/tests/durations.json", "durations.json of 2026-09-22"),
                        (nightly_dir(root) / "timings.json", "the last measured run")):
        try:
            raw = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        table.update({k: v for k, v in raw.items() if isinstance(v, (int, float))})
        labels.insert(0, label)
    return table, " over ".join(labels) or "no table"


#: seconds of one worker per test function with no measurement. Measured
#: 2027-01-01 (2,834 tests in 103 files, one worker, load 7-14): 0.2 s outside
#: the five whole-tree files, which alone took 29 of the 38 minutes
PER_TEST_SECONDS = 0.22


def count_tests(source: str) -> int:
    return len(re.findall(r"^\s*(?:async\s+)?def test_", source, re.M))


def slow_files(picked: Iterable[str]) -> Set[str]:
    """The picked files `-m "not slow"` leaves out, by the conftest's own rule."""
    from tools.omr.tests import conftest as F
    return {t for t in picked if (t in F._SLOW_BY_DURATION if t in F._MEASURED_DURATIONS
                                  else F._file_matches_slow_content(ROOT / t))}


def estimate(picked: Iterable[str], sources: Dict[str, str], table: Dict[str, float],
             workers: int) -> Tuple[int, float, int]:
    """(test functions, minutes, files with no measurement)."""
    n, seconds, unmeasured = 0, 0.0, 0
    for t in picked:
        c = count_tests(sources.get(t, ""))
        n += c
        if t in table:
            seconds += table[t]
        else:
            seconds += c * PER_TEST_SECONDS
            unmeasured += 1
    return n, seconds / 60.0 / max(workers, 1), unmeasured


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.omr.tests.covering", description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--head", help="a commit instead of the working tree (replaying a past change; not with --run)")
    ap.add_argument("--files", nargs="+", help="treat every name in these files as changed")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--slow", action="store_true", help="with --run, include the selected slow files too")
    ap.add_argument("--why", action="store_true", help="say why each file is selected")
    a = ap.parse_args(argv)
    if a.run and a.head:
        ap.error("--run runs the working tree; it cannot run --head")

    sources = read_tree(ROOT, a.head)
    sel = select(ROOT, a.base, a.head, a.files, sources)
    for t, why in sorted(sel["tests"].items()):
        print(f"{t}\t# {why}" if a.why else t)
    table, label = timing_table()
    skipped = set() if a.slow else slow_files(sel["tests"])
    n, minutes, unmeasured = estimate(set(sel["tests"]) - skipped, sources, table, a.workers)
    print(f"-- {len(sel['files'])} changed files -> {len(sel['tests'])} of {sel['all_tests']} test files "
          f"({sel['by_change']} for the change, {len(sel['tests']) - sel['by_change']} tree-wide), "
          f"{len(skipped)} of them slow-tier (not run without --slow); about {n} test functions to run", file=sys.stderr)
    print(f"-- roughly {minutes:.0f} min at {a.workers} workers (times from {label}; "
          f"{unmeasured} files unmeasured, priced by test count)", file=sys.stderr)
    if sel["unparsed"]:
        print(f"-- could not parse: {' '.join(sel['unparsed'])}", file=sys.stderr)
    if sel["everything"]:
        print("-- THIS CHANGE REACHES MOST OF THE SUITE: run the whole fast tier "
              "(pytest -m \"not slow\" tools/omr/tests -n 4). " + "; ".join(sel["everything"]), file=sys.stderr)
        return EXIT_RUN_EVERYTHING
    if not a.run or not sel["tests"]:
        return 0
    cmd = ["nice", "-n", "19", sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
           "-n", str(a.workers)]
    if not a.slow:
        cmd += ["-m", "not slow"]
    return subprocess.run(cmd + sorted(sel["tests"]), cwd=str(ROOT)).returncode


if __name__ == "__main__":
    sys.exit(main())
