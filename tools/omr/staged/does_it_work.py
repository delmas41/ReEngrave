"""ROADMAP 2.765 -- "DOES THIS CHANGE WORK?": one command, his answered pages, from the saved reads, in minutes.

    python3 -m tools.omr.staged.does_it_work [--on OMR_X ...] [--off OMR_Y ...] [--pages all|brahms|litolff|brahms:19,litolff:1,5]
                                             [--keep DIR] [--jobs 2] [--json] [--no-cache] [--any-load]
                                             [--base REF|read] [--where-it-fires] [--accept-stale]
    python3 -m tools.omr.staged.does_it_work --refresh READ_DIR [--keep DIR]      # keep the gathers of a finished overnight read

PATH: STAGED, a CHECKING TOOL ONLY. It decides nothing, changes no reader, verdict or byte of any exported file (`reach.NOT_A_STAGE`,
`DERIVED_CHECK = True`). It writes no second pipeline: each slice is `case_book.decide` (the real `pipeline.decide` over the saved GATHER
rows, then `export.to_musicxml` under `lane_report.traced_export`; `decide` below, which leaves verdict bases unspelled as a page read
does), scored by `bar_truth.compare_files`.

TWO ARMS: `base` = MAIN's code and defaults (where this branch left `origin/main`, extracted and kept under `<keep>/base/`, its arms kept
for everyone); `changed` = the working tree plus `--on` / `--off`.

WHY (Sean, 2027-01-01): *"We should be able to figure out if something is working very easily."*

THE KEPT GATHER (`library/_answered-pages-gather/<tree>/`, `CURRENT` names the one in use): per slice of the read, the record a REAL page
read saved (`<slice>.rec.json`), the file that read wrote (`<slice>.musicxml`), `manifest.json` (tree, date, the switches set at gather and
the state of every switch on that tree) and `overlays/` (below). Each slice is re-decided with exactly what that read loaded -- its own
pages, nothing from another slice, nothing handed in -- so a rule cannot be flattered by a replay that sees more than a read does.

GATHER SWITCHES. A switch read by a GATHER reader changes what is on the page; a kept gather holds the rows of ONE state of it. Where a real
paired read saved the rows of both states (`OVERLAYS`: a reader whose rows are its own quantity), the tool swaps those rows and says so.
Every other GATHER switch is reported as NEEDS A REAL READ, and a run that names one never ends in CLEAN.

STALE READ. A GATHER reader that was switched on by default AFTER the pages were read files rows the kept gather does not have (the
same-print rule, 2.752: a re-decide showed a lost tie a current read does not have). The report then says so at its TOP, and ends
`STALE READ` (exit 2) where it would have said CLEAN, unless `--accept-stale`. Rows of an older paired read swapped in do not lift it.
Only switches are seen: a reader added with no switch shows only in the "GATHER code differs" note.

BROKEN: one of his answers right -> wrong or gone, unwritten -> wrong, or a tie / slur / word / dynamic / articulation he judged that was
drawn (black, or blue with its kind open) and is now missing or wrong (the scorer files the blue ones under `seen->wrong` /
`seen->unwritten`, which no right->wrong count holds: the Flute tie of 12-31).

Exit 0 CLEAN; 1 NOT CLEAN; 2 cannot say (a named switch needs a real read, the kept read is stale, a slice failed, or the machine was
too busy to start).

IT SHARES THE MACHINE (2027-01-01: load 160, swap full, Sean in Pro Tools): 2 processes by default, each up to 7 GB; it refuses to start (and waits
between slices) while the 1-minute load is above `LOAD_LIMIT` (`--any-load` overrides) and drops to 1 process where the load is above the core count.
"""
from __future__ import annotations

import argparse
import ast
import inspect
import gzip
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

#: An instrument, not a consumer: it names quantities of a saved read to swap rows between two real reads and to report, never to decide.
DERIVED_CHECK = True

ROOT = pathlib.Path(__file__).resolve().parents[3]
KEEP_ROOT = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_answered-pages-gather")

#: THE 14 ANSWERED PAGES: plate -> pdf page indices. The pocket-size Litolff (imslp984073) is never here.
ANSWERED: Dict[str, Tuple[int, ...]] = {"brahms": (1, 4, 5, 8, 14, 19, 25), "litolff-fullsize": (1, 2, 3, 5, 7, 8, 9)}
SHORT = {"brahms": "Brahms (Breitkopf)", "litolff-fullsize": "Litolff (full size)"}
#: the slices one page read takes, as the landing reads take them: name -> (plate, pages loaded, answered pages scored). Biggest first.
SLICES: Dict[str, Tuple[str, str, Tuple[int, ...]]] = {
    "lit69": ("litolff-fullsize", "6-9", (7, 8, 9)),
    "lit03": ("litolff-fullsize", "0-3", (1, 2, 3)),
    "bra35": ("brahms", "3-5", (4, 5)),
    "lit45": ("litolff-fullsize", "4-5", (5,)),
    "bra1819": ("brahms", "18-19", (19,)),
    "bra1314": ("brahms", "13-14", (14,)),
    "bra2425": ("brahms", "24-25", (25,)),
    "bra78": ("brahms", "7-8", (8,)),
    "bra01": ("brahms", "0-1", (1,)),
}

#: THE GATHER SWITCHES A KEPT GATHER CAN JUDGE: the reader's rows are of these quantities and no other, so the rows a real read saved with
#: the switch on and off can be swapped. `only_with`: the switch moved only the subjects whose row's detail holds this key.
OVERLAYS: Dict[str, Dict[str, Any]] = {
    "OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE": dict(
        quantities=("far_head_ledger_position", "far_head_owner_ledger"), only_with="half_note_by_white_inside"),
    "OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS": dict(quantities=("same_print",), only_with=None),
    "OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT": dict(quantities=("sign_at_notes_height_ink",), only_with=None),
}

BROKEN_MOVES = ("right->wrong", "right->gone", "unwritten->wrong", "seen->wrong", "seen->unwritten")
GAINED_MOVES = ("wrong->right", "unwritten->right", "seen->right")
RED, BLUE = "#D00000", "#1F6FEB"
#: the 1-minute load above which nothing is started (the machine is shared; `--any-load` overrides)
LOAD_LIMIT = 20.0


def check_load(any_load: bool, load: Optional[float] = None) -> None:
    load = os.getloadavg()[0] if load is None else load
    if load > LOAD_LIMIT and not any_load:
        print("not started: the 1-minute load is %.0f, above the limit of %.0f (the machine is shared). Run it again when `uptime` shows "
              "less, or say --any-load." % (load, LOAD_LIMIT), file=sys.stderr)
        raise SystemExit(2)


# ───────────────────────────── 1. switches ─────────────────────────────

def _on(value: Optional[str], default_on: bool) -> bool:
    v = (value or "").strip().lower()
    if not v:
        return default_on
    return v not in ("0", "false", "no", "off")


#: where GATHER starts: everything these reach is code that runs while the page is read
GATHER_ROOTS = (("tools/omr/staged/gather.py", "gather"), ("tools/omr/staged/pipeline.py", "prepare_pages"))
Node = Tuple[str, str]      # (file, top-level def / class / assigned name)


def _module_graph(files: Sequence[pathlib.Path], root: pathlib.Path) -> Tuple[Dict[Node, Set[Node]], Dict[str, Dict[str, int]]]:
    """A static call-and-reference graph over top-level names: `edges[(file, name)]` = the (file, name)s its body refers to (a call, or a
    function handed on as a value, resolved through the file's imports). Returns (edges, {file: {top-level name: first line}})."""
    trees: Dict[str, ast.Module] = {}
    for f in files:
        try:
            trees[f.relative_to(root).as_posix()] = ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue

    def file_of(parts: Sequence[str]) -> Optional[str]:
        for cand in ("/".join(parts) + ".py", "/".join(parts) + "/__init__.py"):
            if cand in trees:
                return cand
        return None

    tops: Dict[str, Dict[str, ast.AST]] = {}
    for rel, tree in trees.items():
        names: Dict[str, ast.AST] = {}
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                names[n.name] = n
            elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    if isinstance(t, ast.Name):
                        names[t.id] = n
        tops[rel] = names
    edges: Dict[Node, Set[Node]] = {}
    for rel, tree in trees.items():
        mods: Dict[str, str] = {}         # local alias -> module file
        froms: Dict[str, Node] = {}       # local name -> (module file, name)
        pkg = rel.split("/")[:-1]
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                base = pkg[:len(pkg) - (n.level - 1)] if n.level else []
                base = base + (n.module.split(".") if n.module else [])
                for a in n.names:
                    sub = file_of(base + [a.name])
                    if sub:
                        mods[a.asname or a.name] = sub
                    elif file_of(base):
                        froms[a.asname or a.name] = (file_of(base), a.name)
        for name, node in tops[rel].items():
            out = edges.setdefault((rel, name), set())
            for x in ast.walk(node):
                if isinstance(x, ast.Name):
                    if x.id in froms:
                        out.add(froms[x.id])
                    elif x.id in tops[rel] and x.id != name:
                        out.add((rel, x.id))
                elif isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id in mods:
                    out.add((mods[x.value.id], x.attr))
    return edges, {rel: {k: v.lineno for k, v in names.items()} for rel, names in tops.items()}


def _reach(edges: Dict[Node, Set[Node]], roots: Sequence[Node] = GATHER_ROOTS) -> Set[Node]:
    seen: Set[Node] = set()
    todo = [n for n in roots if n in edges]
    while todo:
        n = todo.pop()
        if n in seen:
            continue
        seen.add(n)
        todo.extend(edges.get(n, ()))
    return seen


def gather_switches(root: pathlib.Path = ROOT, files: Optional[Sequence[pathlib.Path]] = None) -> Tuple[Dict[str, List[str]], Set[str]]:
    """({switch with a GATHER part: the files where GATHER reads it}, every file holding code GATHER reaches). Derived from the tree, never
    listed by hand: every read of the switch (`stale_default_text.find_reads`) and every use of its reading function, asked whether
    GATHER reaches it. Static: a method reached only through an object is counted with its class."""
    from . import stale_default_text as S
    files = files if files is not None else S._py_files(root / "tools" / "omr")
    edges, lines = _module_graph(files, root)
    reached = _reach(edges)
    readers: Dict[Node, Set[str]] = {}
    out: Dict[str, Set[str]] = {}
    for r in S.find_reads(list(files)):
        rel = pathlib.PurePosixPath(r.rel).as_posix()
        if r.helper_arg is not None:             # `_on("OMR_X")`: the switch is asked where the helper is called
            owner = max(((ln, k) for k, ln in lines.get(rel, {}).items() if ln <= r.line), default=(0, ""))[1]
        else:
            owner = (r.func or "").split(".")[0]
        if not owner:
            continue
        readers.setdefault((rel, owner), set()).add(r.flag)
        if (rel, owner) in reached:
            out.setdefault(r.flag, set()).add(rel)
    for node, uses in edges.items():
        if node in reached:
            for used in uses:
                for flag in readers.get(used, ()):
                    out.setdefault(flag, set()).add(node[0])
    return {k: sorted(v) for k, v in out.items()}, {f for f, _n in reached}


_STATES_PROG = ("import json,sys,os\nsys.path.insert(0,'.')\n"
                "from tools.omr.staged import stale_default_text as S\n"
                "st=S.resolve(S.find_reads(S._py_files(S._ROOT/'tools'/'omr')))\n"
                "print('@@'+json.dumps({k:v.state for k,v in st.items()}))\n")


def switch_states(tree: pathlib.Path) -> Dict[str, str]:
    """{switch: ON / OFF / UNRESOLVED} of the tree at `tree`, by calling each reading function with no `OMR_*` set (a child process)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("OMR_")}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(tree))
    p = subprocess.run([sys.executable, "-c", _STATES_PROG], cwd=str(tree), env=env, capture_output=True, text=True)
    line = [x for x in p.stdout.splitlines() if x.startswith("@@")]
    if p.returncode or not line:
        raise RuntimeError("could not read the switch defaults of %s: %s" % (tree, p.stderr[-1500:]))
    return json.loads(line[-1][2:])


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT)] + list(args), capture_output=True, text=True, check=True).stdout


def tree_key() -> str:
    """A hash of the code the run decides with: HEAD plus every uncommitted change under `tools/` and `data/` (new files too)."""
    h = hashlib.sha1()
    h.update(_git("rev-parse", "HEAD:tools", "HEAD:data").encode())
    code = ("--", "tools", "data", ":(exclude)tools/omr/tests")
    h.update(_git("diff", "HEAD", *code).encode())
    for f in _git("ls-files", "--others", "--exclude-standard", *code).splitlines():
        h.update(f.encode())
        h.update((ROOT / f).read_bytes())
    return h.hexdigest()[:16]


#: what a decide does not import: a change there leaves the decided file the same
NOT_DECIDE_CODE = (":(exclude)tools/omr/tests", ":(exclude)tools/omr/staged/does_it_work.py")


def base_commit(ref: Optional[str] = None) -> str:
    """The main commit the base arm is decided from: where this branch left `origin/main` (or `ref`)."""
    if ref:
        return _git("rev-parse", ref + "^{commit}").strip()
    try:
        return _git("merge-base", "HEAD", "origin/main").strip()
    except subprocess.CalledProcessError:
        return _git("rev-parse", "HEAD").strip()


def same_code_as(commit: str) -> bool:
    """Does the working tree decide with exactly `commit`'s code?"""
    spec = ("--", "tools", "data") + NOT_DECIDE_CODE
    return not _git("diff", "--name-only", commit, *spec).strip() and not _git("ls-files", "--others", "--exclude-standard", *spec).strip()


def commit_key(commit: str) -> str:
    return hashlib.sha1(_git("rev-parse", commit + ":tools", commit + ":data").encode()).hexdigest()[:16]


def commit_tree(keep: pathlib.Path, commit: str) -> pathlib.Path:
    """`commit`'s `tools/` and `data/`, extracted once under the kept gather -- the code the base arm runs."""
    tree = keep / "base" / commit[:12]
    if not (tree / ".done").exists():
        tmp = keep / "base" / ("%s.%d" % (commit[:12], os.getpid()))
        tmp.mkdir(parents=True, exist_ok=True)
        a = subprocess.Popen(["git", "-C", str(ROOT), "archive", commit, "tools", "data"], stdout=subprocess.PIPE)
        subprocess.run(["tar", "x", "-C", str(tmp)], stdin=a.stdout, check=True)
        if a.wait():
            raise SystemExit("commit %s is not in this clone (git fetch)" % commit)
        (tmp / ".done").touch()
        if (tree / ".done").exists():          # another run made it meanwhile
            shutil.rmtree(tmp)
        else:
            shutil.rmtree(tree, ignore_errors=True)
            tmp.rename(tree)
    return tree


def commit_states(keep: pathlib.Path, commit: str) -> Dict[str, str]:
    f = keep / "cache" / ("states-commit-%s.json" % commit[:12])
    if f.exists():
        return json.loads(f.read_text())
    st = switch_states(commit_tree(keep, commit))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(st))
    return st


def _top_defs(source: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for n in ast.parse(source).body:
        names = [n.name] if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else [
            t.id for t in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else [])
            if isinstance(t, ast.Name)]
        for name in names:
            out[name] = ast.dump(n)
    return out


def changed_nodes(commit: str) -> Set[Node]:
    """The top-level functions, classes and names this tree changes, adds or drops against `commit`."""
    out: Set[Node] = set()
    new = _git("ls-files", "--others", "--exclude-standard", "--", "tools/omr").splitlines()
    for rel in sorted(set((changed_since(commit) or []) + [x for x in new if x.endswith(".py") and "/tests/" not in x])):
        try:
            before = _top_defs(_git("show", "%s:%s" % (commit, rel)))
        except (subprocess.CalledProcessError, SyntaxError):
            before = {}
        try:
            after = _top_defs((ROOT / rel).read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            after = {}
        out |= {(rel, k) for k in set(before) | set(after) if before.get(k) != after.get(k)}
    return out


#: where the deciding stages start
DECIDE_ROOTS = (("tools/omr/staged/case_book.py", "decide"),)


def read_only_changes(changed: Set[Node], root: pathlib.Path = ROOT) -> Tuple[List[str], List[str]]:
    """(changed code only GATHER reaches, changed code both GATHER and the deciding stages reach), as `file:name`."""
    from . import stale_default_text as S
    edges, _lines = _module_graph(S._py_files(root / "tools" / "omr"), root)
    g, d = _reach(edges), _reach(edges, DECIDE_ROOTS)
    return (sorted("%s:%s" % n for n in changed & g - d), sorted("%s:%s" % n for n in changed & g & d))


def states_cached(keep: pathlib.Path) -> Dict[str, str]:
    f = keep / "cache" / ("states-%s.json" % tree_key())
    if f.exists():
        return json.loads(f.read_text())
    st = switch_states(ROOT)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(st))
    return st


def changed_since(commit: str, files: Optional[Sequence[str]] = None) -> Optional[List[str]]:
    """Files under `tools/omr` that differ between `commit` and the working tree (None: the commit is not in this clone)."""
    try:
        out = _git("diff", "--name-only", commit, "--", *(files or ["tools/omr"]))
    except subprocess.CalledProcessError:
        return None
    return [x for x in out.splitlines() if x.endswith(".py") and "/tests/" not in x]


# ───────────────────────────── 2. the kept gather ─────────────────────────────

def _rows(record: dict) -> Iterable[Tuple[str, dict]]:
    for kind in ("observations", "abstentions"):
        for r in record.get(kind) or []:
            yield kind, r


def _boxes(record: dict, subjects: Set[str]) -> Dict[str, Any]:
    return {r["subject"]: (r.get("detail") or {}).get("bbox_page_px") for r in record["observations"]
            if r.get("quantity") == "glyph_box" and r["subject"] in subjects}


def harvest_overlay(flag: str, off_rec: dict, on_rec: dict) -> Dict[str, Any]:
    """The rows the switch's reader filed in a real read with it OFF and in one with it ON, for the subjects it moved."""
    spec = OVERLAYS[flag]
    qs = set(spec["quantities"])
    subjects: Optional[Set[str]] = None
    if spec["only_with"]:
        subjects = {r["subject"] for _k, r in _rows(on_rec) if r.get("quantity") in qs and spec["only_with"] in (r.get("detail") or {})}

    def take(rec: dict) -> Dict[str, list]:
        out: Dict[str, list] = {}
        for kind, r in _rows(rec):
            if r.get("quantity") in qs and (subjects is None or r["subject"] in subjects):
                out.setdefault(r["subject"], []).append([kind, r])
        return out

    off, on = take(off_rec), take(on_rec)
    if subjects is None:
        subjects = set(off) | set(on)
    glyphs = {s for s in subjects if s.startswith("glyph/")}
    return dict(flag=flag, quantities=sorted(qs), subjects=sorted(subjects), off=off, on=on, boxes=_boxes(on_rec, glyphs))


def apply_overlay(record: dict, overlay: dict, state: str) -> Dict[str, int]:
    """Replace, on `record`, the overlay's subjects' rows of its quantities with the rows of `state` ('on' / 'off'). A subject whose box
    on this record is not the box the overlay's read saw is left alone and counted (the same number may be another mark)."""
    qs, subjects = set(overlay["quantities"]), set(overlay["subjects"])
    boxes = overlay.get("boxes") or {}
    here = _boxes(record, set(boxes))
    moved = {s for s in boxes if here.get(s) != boxes[s]}
    subjects -= moved
    n_removed = 0
    for kind in ("observations", "abstentions"):
        keep = [r for r in record.get(kind) or [] if not (r.get("quantity") in qs and r.get("subject") in subjects)]
        n_removed += len(record.get(kind) or []) - len(keep)
        record[kind] = keep
    highest = 0
    for _k, r in _rows(record):
        tail = str(r.get("id", "")).split(":")[-1]
        highest = max(highest, int(tail) if tail.isdigit() else 0)
    added = [(s, kind, r) for s, rows in overlay[state].items() if s in subjects for kind, r in rows]
    added.sort(key=lambda x: int(str(x[2].get("id", "0:0")).split(":")[-1] or 0))
    for n, (_s, kind, r) in enumerate(added, 1):
        pre = str(r.get("id", "obs:0")).split(":")[0]
        record[kind].append(dict(r, id="%s:%d" % (pre, highest + n)))
    return dict(removed=n_removed, added=len(added), subjects=len(subjects), box_mismatch=len(moved))


def _clone(src: pathlib.Path, dst: pathlib.Path) -> None:
    dst.unlink(missing_ok=True)
    if subprocess.run(["cp", "-c", str(src), str(dst)], capture_output=True).returncode:
        shutil.copy2(src, dst)           # not an APFS volume


def resolve_keep(arg: Optional[str]) -> pathlib.Path:
    if arg:
        return pathlib.Path(arg)
    cur = KEEP_ROOT / "CURRENT"
    if not cur.exists():
        raise SystemExit("no kept gather at %s -- make one with --refresh <read dir>" % KEEP_ROOT)
    return KEEP_ROOT / cur.read_text().strip()


def _provenance(path: pathlib.Path, required: bool = True) -> Optional[dict]:
    """The record's `provenance` block, read from the end of a large file without loading it. None where it has none and it is not
    required: such a record is a re-decide of saved rows, not a page read."""
    with open(path, "rb") as fh:
        fh.seek(max(0, path.stat().st_size - 400_000))
        tail = fh.read().decode("utf-8", "replace")
    i = tail.rfind('"provenance":')
    if i < 0:
        if not required:
            return None
        raise SystemExit("%s carries no provenance" % path)
    return json.JSONDecoder().raw_decode(tail[i + len('"provenance":'):].lstrip())[0]


def _states_of_commit(commit: str) -> Dict[str, str]:
    with tempfile.TemporaryDirectory(prefix="diw-tree-") as d:
        a = subprocess.Popen(["git", "-C", str(ROOT), "archive", commit, "tools"], stdout=subprocess.PIPE)
        subprocess.run(["tar", "x", "-C", d], stdin=a.stdout, check=True)
        if a.wait():
            raise SystemExit("commit %s is not in this clone (git fetch)" % commit)
        return switch_states(pathlib.Path(d))


def newer_gather_switches(states: Sequence[Dict[str, str]], gswitch: Dict[str, List[str]], manifest: dict,
                          slices: Sequence[str]) -> Dict[str, List[str]]:
    """{GATHER switch ON by default today (in any tree of `states`) and not ON when a slice was read: those slices}. What its reader
    files is not in that slice's kept rows. A switch the read's environment set counts as the read had it."""
    out: Dict[str, List[str]] = {}
    for f in sorted(gswitch):
        if not any(st.get(f) == "ON" for st in states):
            continue
        for n in slices:
            e = manifest["slices"][n]
            if not _on(e["env"].get(f), e["states"].get(f) == "ON"):
                out.setdefault(f, []).append(n)
    return out


def stale_lines(stale: Dict[str, List[str]], manifest: dict, accepted: bool = False) -> List[str]:
    if not stale:
        return []
    trees = sorted({manifest["slices"][n]["commit"][:9] for ns in stale.values() for n in ns})
    L = ["STALE READ%s: %d GATHER switch(es) are ON by default today that were not when these pages were read (tree %s):" % (
        " (accepted)" if accepted else "", len(stale), ", ".join(trees))]
    for f, ns in stale.items():
        old = sorted({e["commit"][:9] for e in manifest["overlays"].values() if e["flag"] == f and e["slice"] in ns})
        L.append("  %s%s" % (f, " (its rows are borrowed from an older paired read, tree %s)" % ", ".join(old) if old else ""))
    L.append("Results for marks those readers touch are from an older read -- refresh the kept read.")
    return L


def refresh(read_dir: pathlib.Path, keep_arg: Optional[str], say=print) -> pathlib.Path:
    """Keep the gathers of a finished read: `<slice>.unset.rec.json` + `.musicxml` of every slice whose unset arm is `.done` (a
    slice the read has not finished stays as the kept gather had it); where the `on` arm is done too and set a switch in `OVERLAYS`,
    its rows are harvested. Older overlays are carried over, each with its own tree and date."""
    from .record_io import load_record
    done = [n for n in SLICES if (read_dir / (n + ".unset.done")).exists()]
    if not done:
        raise SystemExit("no finished unset arm in %s" % read_dir)
    commits = {n: _provenance(read_dir / (n + ".unset.rec.json"))["commit"] for n in done}
    old = None
    if not keep_arg and (KEEP_ROOT / "CURRENT").exists():
        old = resolve_keep(None)
    newest = commits[done[0]]
    keep = pathlib.Path(keep_arg) if keep_arg else KEEP_ROOT / ("%s-%s" % (newest[:9], time.strftime("%Y%m%d")))
    (keep / "overlays").mkdir(parents=True, exist_ok=True)
    mf = keep / "manifest.json"
    man = json.loads(mf.read_text()) if mf.exists() else dict(slices={}, overlays={})
    if old and old != keep and (old / "manifest.json").exists():
        prev = json.loads((old / "manifest.json").read_text())
        for n, e in prev["slices"].items():
            if n not in done:
                for suf in (".rec.json", ".musicxml"):
                    _clone(old / (n + suf), keep / (n + suf))
                man["slices"][n] = e
        for k, e in prev["overlays"].items():
            if (old / "overlays" / k).exists():
                _clone(old / "overlays" / k, keep / "overlays" / k)
                man["overlays"].setdefault(k, e)
    states: Dict[str, Dict[str, str]] = {}
    gs = gather_switches()[0]           # of this tree, once: it takes about half a minute
    for n in done:
        prov = _provenance(read_dir / (n + ".unset.rec.json"))
        c = prov["commit"]
        if c not in states:
            say("reading the switch defaults of %s" % c[:9])
            states[c] = _states_of_commit(c)
        env = {k: v for k, v in prov["settings"]["env_overrides"].items() if k.startswith("OMR_")}
        on_now = {k: v == "ON" for k, v in states[c].items() if v in ("ON", "OFF")}
        on_now.update({k: _on(v, on_now.get(k, False)) for k, v in env.items()})
        for suf in (".rec.json", ".musicxml"):
            _clone(read_dir / (n + ".unset" + suf), keep / (n + suf))
        man["slices"][n] = dict(commit=c, dirty=prov.get("dirty"), read_dir=str(read_dir), env=env, pages=prov["settings"]["args"]["pages"],
                                date=time.strftime("%Y-%m-%d %H:%M", time.localtime((read_dir / (n + ".unset.rec.json")).stat().st_mtime)),
                                gather_switches_on=sorted(k for k in gs if on_now.get(k)), states=states[c])
        # what this slice's rows already lack, as of the day it was kept
        man["slices"][n]["newer_at_refresh"] = sorted(newer_gather_switches([states_cached(keep)], gs, man, [n]))
        say("kept %s (tree %s)" % (n, c[:9]))
        on_rec_path = read_dir / (n + ".on.rec.json")
        if not ((read_dir / (n + ".on.done")).exists() and on_rec_path.exists()):
            continue
        on_prov = _provenance(on_rec_path, required=False)
        if on_prov is None:
            say("  %s.on is a re-decide, not a page read: no rows taken from it" % n)
            continue
        on_env = on_prov["settings"]["env_overrides"]
        flags = [f for f in OVERLAYS if _on(on_env.get(f), on_now.get(f, False)) != on_now.get(f, False)]
        if not flags:
            continue
        a = load_record(str(keep / (n + ".rec.json")))["record"]
        b = load_record(str(on_rec_path))["record"]
        for f in flags:
            # the arm with the switch on may be either one
            pair = (a, b) if _on(on_env.get(f), on_now.get(f, False)) else (b, a)
            ov = harvest_overlay(f, *pair)
            name = "%s.%s.json.gz" % (f, n)
            with gzip.open(keep / "overlays" / name, "wt") as fh:
                json.dump(ov, fh)
            man["overlays"][name] = dict(flag=f, slice=n, commit=on_prov["commit"], date=man["slices"][n]["date"],
                                         subjects=len(ov["subjects"]))
            say("  overlay %s: %d marks" % (f, len(ov["subjects"])))
        del a, b
    mf.write_text(json.dumps(man, indent=1))
    for line in stale_lines(newer_gather_switches([states_cached(keep)], gs, man, list(man["slices"])), man):
        say(line)
    if not keep_arg:
        (KEEP_ROOT / "CURRENT").write_text(keep.name)
    return keep


# ───────────────────────────── 3. planning and deciding ─────────────────────────────

def parse_pages(spec: str) -> Dict[str, Set[int]]:
    """`all` | `brahms` | `litolff` | `brahms:19,litolff:1,5` -> {plate: answered pages}. A page he has not answered is refused."""
    names = {"brahms": "brahms", "bra": "brahms", "litolff": "litolff-fullsize", "lit": "litolff-fullsize",
             "litolff-fullsize": "litolff-fullsize"}
    if spec == "all":
        return {k: set(v) for k, v in ANSWERED.items()}
    out: Dict[str, Set[int]] = {}
    plate = None
    for tok in [t for t in re.split(r"[,;\s]+", spec) if t]:
        m = re.fullmatch(r"([a-z-]+):?(\d*)|(\d+)", tok)
        if not m or (m.group(1) and m.group(1) not in names) or (m.group(3) and not plate):
            raise SystemExit("--pages: %r is not a plate or a page (all | brahms | litolff | brahms:19,litolff:1,5)" % tok)
        if m.group(1):
            plate = names[m.group(1)]
            out.setdefault(plate, set())
        num = m.group(2) or m.group(3)
        if num:
            if int(num) not in ANSWERED[plate]:
                raise SystemExit("--pages: %s page %s is not one of his answered pages %s" % (plate, num, ANSWERED[plate]))
            out[plate].add(int(num))
    return {k: v or set(ANSWERED[k]) for k, v in out.items()}


def plan_arm(flags: Dict[str, str], states: Dict[str, str], gswitch: Dict[str, List[str]], manifest: dict, name: str) -> Dict[str, Any]:
    """For one slice and one arm: which overlays to apply, and which GATHER switches stand in a state the kept rows were not read in."""
    e = manifest["slices"][name]
    apply, missing = [], []
    for f in sorted(gswitch):
        now_default = states.get(f)
        if f in flags:
            want = _on(flags[f], now_default == "ON")
        elif now_default in ("ON", "OFF"):
            want = now_default == "ON"
        else:
            continue
        was_default = e["states"].get(f) == "ON"
        had = _on(e["env"].get(f), was_default)
        if want == had:
            continue
        key = "%s.%s.json.gz" % (f, name)
        if key in manifest["overlays"]:
            apply.append([key, "on" if want else "off"])
        else:
            missing.append(f)
    return dict(apply=apply, missing=missing)


def decide(rec: dict) -> Tuple[dict, str]:
    """`case_book.decide` -- the real deciding stages and EXPORT over saved GATHER rows -- with each verdict's basis left unspelled, as a
    page read's own writer and exporter take it (`to_json(lazy_basis=True)`). Spelling every basis was 26% of a three-page re-decide
    (2026-01-01 profile) and nothing here reads the spelled list; the exported file is byte-identical."""
    from . import export as E, lane_report as L
    from .case_book import release_spelled
    from .review import rerun as RR
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    j, summ = log.to_json(lazy_basis=True), log.summary()
    with L.traced_export():
        xml, _report = E.to_musicxml({"record": j, "summary": summ})
    release_spelled()
    return j, xml


def _child(job_path: str) -> int:
    import resource
    job = json.loads(pathlib.Path(job_path).read_text())
    for k in [k for k in os.environ if k.startswith("OMR_")]:
        del os.environ[k]
    os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
    os.environ.update(job["env"])
    t = time.time()
    from .record_io import load_record
    rec = load_record(job["record"])["record"]
    rec["verdicts"] = []
    stats = {}
    for path, state in job["overlays"]:
        with gzip.open(path, "rt") as fh:
            ov = json.load(fh)
        stats[ov["flag"]] = dict(apply_overlay(rec, ov, state), state=state)
    t_load = time.time() - t
    j, xml = decide(rec)
    del rec
    pathlib.Path(job["xml"]).write_text(xml)
    boxes = [dict(subject=o["subject"], quantity="glyph_box", value=o.get("value"), detail=o.get("detail"))
             for o in j["observations"] if o.get("quantity") == "glyph_box"]
    pathlib.Path(job["boxes"]).write_text(json.dumps({"observations": boxes}, default=str))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 30 if sys.platform == "darwin" else 1 << 20)
    pathlib.Path(job["done"]).write_text(json.dumps(dict(load_s=round(t_load, 1), seconds=round(time.time() - t, 1), peak_gb=round(rss, 1),
                                                        overlays=stats, env_read=sorted(getattr(sys, "_diw_env_read", ())) or None)))
    return 0


#: starts a decide child. It notes every `OMR_*` the run ASKS FOR, from before the first import of `tools`: a switch never asked for in a
#: run cannot have changed it (`--where-it-fires`). The child's code is this file; the code it decides with is the tree it runs in.
LAUNCHER = """import os, sys, importlib.util
read = sys._diw_env_read = set()
_get = os._Environ.__getitem__
def getitem(self, key):
    if isinstance(key, str) and key.startswith('OMR_'):
        read.add(key)
    return _get(self, key)
os._Environ.__getitem__ = getitem
sys.path.insert(0, os.getcwd())
import tools.omr.staged
spec = importlib.util.spec_from_file_location('tools.omr.staged.does_it_work', sys.argv[1])
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
sys.exit(m._child(sys.argv[2]))
"""


def skip_proof(flags: Sequence[str], base_done: dict, base_plan: dict, plan: dict, manifest: dict) -> bool:
    """Is the changed arm of one slice PROVABLY the base arm, the code being the same? Only where the base run never asked for any of
    the flipped switches AND both arms swap the same rows (an overlay that moved no mark swaps none)."""
    read = base_done.get("env_read")
    if read is None or set(flags) & set(read):
        return False
    swaps = lambda p: [(k, st) for k, st in p["apply"] if manifest["overlays"][k]["subjects"]]      # noqa: E731
    return swaps(base_plan) == swaps(plan) and not set(flags) & set(plan["missing"])


def _run_job(job: dict, work: pathlib.Path) -> dict:
    jp = work / (job["id"] + ".job.json")
    jp.write_text(json.dumps(job))
    env = {k: v for k, v in os.environ.items() if not k.startswith("OMR_")}
    tree = str(job.get("tree") or ROOT)
    env.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=tree)
    with open(work / (job["id"] + ".log"), "w") as log:
        rc = subprocess.run([sys.executable, "-c", LAUNCHER, str(pathlib.Path(__file__).resolve()), str(jp)], cwd=tree, env=env,
                            stdout=log, stderr=subprocess.STDOUT).returncode
    if rc or not pathlib.Path(job["done"]).exists():
        tail = (work / (job["id"] + ".log")).read_text()[-2000:]
        return dict(ok=False, error="rc %s: %s" % (rc, tail))
    return dict(ok=True, **json.loads(pathlib.Path(job["done"]).read_text()))


# ───────────────────────────── 4. the report ─────────────────────────────

def colour_counts(xml: str, pages: Set[int]) -> Dict[int, Dict[str, int]]:
    """Red and blue marks in the bars of each page (the page by the notes' `rg` stamp)."""
    root = ET.fromstring(xml.encode())
    out = {p: dict(red=0, blue=0) for p in pages}
    for part in root.findall("part"):
        last = None
        for m in part.findall("measure"):
            pg = next((int(g.split("/")[1]) for g in (el.get("rg") for el in m.iter()) if g), last)
            last = pg
            if pg not in out:
                continue
            for el in m.iter():
                c = (el.get("color") or "").upper()
                if c == RED:
                    out[pg]["red"] += 1
                elif c == BLUE:
                    out[pg]["blue"] += 1
    return out


def drawn_kind(kind: str) -> bool:
    return kind in ("tie", "slash") or kind.startswith("slur") or kind.startswith("mark:")


def item_moved(row: dict) -> bool:
    """The scorer's rows hold the answers that were wrong BOTH times too (`wrong->wrong`): moved only where what is written differs."""
    before, _, after = row["move"].partition("->")
    return before != after or row.get("off") != row.get("on")


def judge_rows(rows: Sequence[dict]) -> Dict[str, List[dict]]:
    """`bar_truth.compare_items` rows -> {gained, broken, drawn_gone, now_blue}. `drawn_gone` (inside `broken`): a mark HE printed that
    the base file drew and the changed file does not, or draws wrong."""
    gained, broken, gone, open_ = [], [], [], []
    for r in rows:
        mv = r["move"]
        if mv in GAINED_MOVES:
            gained.append(r)
        elif mv in BROKEN_MOVES:
            broken.append(r)
            if drawn_kind(r["kind"]) and r.get("truth") not in ("", "none", "not tied") and not mv.startswith("unwritten"):
                gone.append(r)
        elif mv == "right->seen":
            open_.append(r)
    return dict(gained=gained, broken=broken, drawn_gone=gone, now_blue=open_)


def _case_line(r: dict) -> str:
    return "p%d %s [%s] %s: Sean %s | was %s -> now %s  (%s%s)" % (
        r["page"], r.get("where") or "staff %s bar cell %s" % (r["staff"], r["cell"]), r["kind"].replace("mark:", ""), r["sub"],
        r.get("truth") or "none", r.get("off") or "-", r.get("on") or "-", r["move"], ", blue" if r.get("on_flag") == "blue" else "")


def render(out: Dict[str, Any]) -> List[str]:
    L = list(out.get("stale") or [])
    L += ["does it work?  base: %s  |  changed: %s" % (out["base_label"], out["changed_label"]),
         "kept gather: %s" % out["keep"]]
    L.extend(out.get("meter_lines") or ())          # ROADMAP 2.773: first, per scored page, whether the read HAD a meter
    L.extend(out["notes"])
    for plate, p in out["plates"].items():
        L.append("")
        L.append("%s, his answered pages %s: came right %d, broke %d" % (
            SHORT[plate], ", ".join(map(str, p["pages"])), len(p["gained"]), len(p["broken"])))
        L.extend("  BROKEN  " + _case_line(r) for r in p["broken"])
        if p["drawn_gone"]:
            L.append("  drawn then gone (a mark of his the base file drew, black or blue; missing or wrong now), %d:" % len(p["drawn_gone"]))
            L.extend("    " + _case_line(r) for r in p["drawn_gone"])
        else:
            L.append("  drawn then gone: none")
        if p["now_blue"]:
            L.append("  was plain, now only a blue curve of open kind: %d" % len(p["now_blue"]))
        L.append("  red marks %d -> %d, blue %d -> %d" % (p["red"][0], p["red"][1], p["blue"][0], p["blue"][1]))
    L.append("")
    if out["moved"] == 0 and out["files_differ"] == 0:
        L.append("nothing moved: the %d exported files are byte for byte the same" % out["slices"])
    else:
        L.append("%d of %d exported files differ; %d judged items moved" % (out["files_differ"], out["slices"], out["moved"]))
    L.append("time %.0f s (%s)" % (out["seconds"], out["timing"]))
    for w in out["cannot"]:
        L.append("CANNOT SAY: " + w)
    for w in out["failed"]:
        L.append("FAILED: " + w)
    v = verdict(out)
    if out.get("skipped"):
        v += " (%d of %d slices not decided with the switch flipped, listed above)" % (len(out["skipped"]), out["slices"])
    L.append(v)
    return L


def verdict(out: Dict[str, Any]) -> str:
    n = sum(len(p["broken"]) for p in out["plates"].values())
    if n:
        return "NOT CLEAN: %d broken" % n
    if out["failed"]:
        return "NOT CLEAN: 0 broken seen, but %d run(s) failed" % len(out["failed"])
    if out["cannot"]:
        return "NOT CLEAN: 0 broken in what could be replayed; needs a real read of the pages it touches"
    if out.get("stale"):
        if not out.get("accept_stale"):
            return "STALE READ: 0 broken on the kept read, but it is older than today's GATHER readers (top of this report)"
        return "CLEAN (stale read accepted)"
    return "CLEAN"


def exit_code(out: Dict[str, Any]) -> int:
    v = verdict(out)
    if v.startswith("CLEAN"):
        return 0
    return 1 if any(p["broken"] for p in out["plates"].values()) else 2


# ───────────────────────────── 5. the run ─────────────────────────────

def run(on: Sequence[str], off: Sequence[str], pages: str = "all", keep_arg: Optional[str] = None, jobs: int = 2, cache: bool = True,
        any_load: bool = False, say=lambda m: print(m, file=sys.stderr, flush=True), base: Optional[str] = None,
        where_it_fires: bool = False, accept_stale: bool = False) -> Dict[str, Any]:
    t0 = time.time()
    want = parse_pages(pages)
    check_load(any_load)
    keep = resolve_keep(keep_arg)
    man = json.loads((keep / "manifest.json").read_text())
    from . import bar_truth as BT
    truth = BT.load_truth(None)
    say("reading the switches of this tree (about a minute the first time for a tree)")
    gswitch, gather_code = gather_switches()
    states = states_cached(keep)
    named = {f: "1" for f in on}
    named.update({f: "0" for f in off})
    unknown = [f for f in named if f not in states]
    if unknown:
        raise SystemExit("no code in this tree reads %s -- a switch nobody reads would say CLEAN about nothing" % ", ".join(unknown))
    mode = "kept" if base == "read" else "switches"
    commit = None if mode == "kept" else base_commit(base)
    same = bool(commit) and same_code_as(commit)
    bstates = commit_states(keep, commit) if commit else {}

    todo = []
    not_kept = []
    for n, (plate, _pp, answered) in SLICES.items():
        pg = sorted(set(answered) & want.get(plate, set()))
        if not pg:
            continue
        if n not in man["slices"]:
            not_kept.append("%s pages %s are not in the kept gather" % (plate, pg))
            continue
        todo.append((n, plate, pg))
    t_plan = time.time() - t0

    work = keep / "work" / ("%s-%d" % (time.strftime("%m%d-%H%M%S"), os.getpid()))
    work.mkdir(parents=True, exist_ok=True)
    child = hashlib.sha1((LAUNCHER + inspect.getsource(decide) + inspect.getsource(_child)).encode()).hexdigest()[:8]
    bk = commit_key(commit) if commit else ""
    tk = bk if same else tree_key()
    btree = str(commit_tree(keep, commit)) if commit and not same else None
    # base = the main commit's code and defaults (kept: the first run pays it for everyone); changed = this tree plus --on / --off.
    # `--base read` instead has one arm, against the kept read's own files.
    changed_env = dict({f: "0" for f in off}, **{f: "1" for f in on})
    arms = [("base", {}), ("changed", changed_env)] if mode == "switches" else [("changed", {})]
    specs: List[dict] = []
    plans: Dict[Tuple[str, str], dict] = {}
    for arm, env in arms:
        for n, _plate, _pg in todo:
            plan = plan_arm(env, bstates if arm == "base" else states, gswitch, man, n)
            plans[(arm, n)] = plan
            rec = keep / (n + ".rec.json")
            st = rec.stat()
            key = hashlib.sha1(json.dumps([bk if arm == "base" else tk, child, sorted(env.items()), n, st.st_size, int(st.st_mtime), plan["apply"],
                                           [man["overlays"][k] for k, _ in plan["apply"]]]).encode()).hexdigest()[:20]
            out = keep / "cache" / key
            out.mkdir(parents=True, exist_ok=True)
            specs.append(dict(id="%s.%s" % (n, arm), slice=n, arm=arm, env=env, record=str(rec), key=key,
                              tree=btree if arm == "base" else None,
                              overlays=[[str(keep / "overlays" / k), s] for k, s in plan["apply"]],
                              xml=str(out / "out.musicxml"), boxes=str(out / "boxes.json"), done=str(out / "done.json")))

    load1 = os.getloadavg()[0]
    ncpu = os.cpu_count() or 4
    if jobs > 1 and load1 > ncpu:
        say("load %.0f on %d cores: 1 process instead of %d" % (load1, ncpu, jobs))
        jobs = 1
    results: Dict[str, dict] = {}
    by_key: Dict[str, List[str]] = {}
    spec_by = {s["id"]: s for s in specs}
    t1 = time.time()

    def one(s: dict) -> None:
        if not any_load and os.getloadavg()[0] > LOAD_LIMIT:
            say("  %s waits: the load is above %.0f" % (s["id"], LOAD_LIMIT))
            while os.getloadavg()[0] > LOAD_LIMIT:
                time.sleep(30)
        r = _run_job(s, work)
        for i in by_key[s["key"]]:
            results[i] = r
        say("  %-16s %s" % (s["id"], "%.0f s, %.1f GB" % (r["seconds"], r["peak_gb"]) if r["ok"] else "FAILED"))

    def decide_all(batch: List[dict]) -> None:
        pending = []
        for s in batch:
            if cache and pathlib.Path(s["done"]).exists():
                results[s["id"]] = dict(ok=True, cached=True, **json.loads(pathlib.Path(s["done"]).read_text()))
            elif s["key"] in by_key:
                first = by_key[s["key"]][0]
                by_key[s["key"]].append(s["id"])           # the two arms are the same run: decide once
                if first in results:
                    results[s["id"]] = results[first]
            else:
                pathlib.Path(s["done"]).unlink(missing_ok=True)
                by_key[s["key"]] = [s["id"]]
                pending.append(s)
        say("re-deciding %d %s slice run(s), %d already done, %d processes" % (len(pending), batch[0]["arm"] if batch else "",
                                                                          len(batch) - len(pending), jobs))
        with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
            list(ex.map(one, pending))

    skipped: Dict[str, str] = {}
    flipped = [f for f, v in named.items() if _on(v, states.get(f) == "ON") != (states.get(f) == "ON")]
    if where_it_fires and mode == "switches" and same and flipped:
        decide_all([s for s in specs if s["arm"] == "base"])
        rest = []
        for s in [s for s in specs if s["arm"] == "changed"]:
            b = results[s["slice"] + ".base"]
            if b["ok"] and skip_proof(flipped, b, plans[("base", s["slice"])], plans[("changed", s["slice"])], man):
                for k in ("xml", "boxes"):
                    s[k] = spec_by[s["slice"] + ".base"][k]
                results[s["id"]] = dict(b, cached=True)
                skipped[s["slice"]] = "its base run never asked for the switch and no row differs"
            else:
                rest.append(s)
        if rest:
            decide_all(rest)
    else:
        decide_all([s for s in specs if s["arm"] == "base"])
        decide_all([s for s in specs if s["arm"] == "changed"])
    t_decide = time.time() - t1

    t2 = time.time()
    plates: Dict[str, dict] = {}
    failed, moved, differ, nslices = [], 0, 0, 0
    overlay_used: Dict[str, Set[str]] = {}
    meters: List[str] = []
    no_meter = dict(off=0, on=0)
    for n, plate, pg in todo:
        bid, cid = n + ".base", n + ".changed"
        bad = [i for i in (bid, cid) if i in spec_by and not results[i]["ok"]]
        if bad:
            failed.extend("%s: %s" % (i, results[i]["error"].strip().splitlines()[-1]) for i in bad)
            continue
        nslices += 1
        if mode == "switches":
            a_xml = pathlib.Path(spec_by[bid]["xml"]).read_text()
            a_boxes = spec_by[bid]["boxes"]
        else:
            a_xml = (keep / (n + ".musicxml")).read_text()
            a_boxes = spec_by[cid]["boxes"]
        b_xml = pathlib.Path(spec_by[cid]["xml"]).read_text()
        b_boxes = spec_by[cid]["boxes"]
        differ += a_xml != b_xml
        p = plates.setdefault(plate, dict(pages=[], gained=[], broken=[], drawn_gone=[], now_blue=[], red=[0, 0], blue=[0, 0]))
        ca, cb = colour_counts(a_xml, set(pg)), colour_counts(b_xml, set(pg))
        for page in pg:
            try:
                res = BT.compare_files(a_xml, b_xml, plate, pages=[page], truth=truth, off_record=a_boxes, on_record=b_boxes)
            except Exception as e:      # a page that cannot be scored is never a clean one
                failed.append("%s page %d: the scorer failed: %s: %s" % (plate, page, type(e).__name__, e))
                continue
            if not res["pages_both"]:
                failed.append("%s page %d: not held by both files, not checked" % (plate, page))
                continue
            p["pages"].append(page)
            meters.extend("%s %s" % (SHORT[plate], line) for line in BT.meter_lines(dict(meter=res["meter"])))
            for arm in no_meter:
                no_meter[arm] += res["no_meter_bar_rests_wrong"][arm]
            moved += sum(1 for r in res["rows"] if item_moved(r))
            for k, v in judge_rows(res["rows"]).items():
                p[k].extend(v)
            for i, c in enumerate((ca, cb)):
                p["red"][i] += c[page]["red"]
                p["blue"][i] += c[page]["blue"]
        for i in (bid, cid):
            for f in results.get(i, {}).get("overlays") or {}:
                overlay_used.setdefault(f, set()).add(n)
    for p in plates.values():
        p["pages"].sort()
        for k in ("broken", "drawn_gone", "gained"):
            p[k].sort(key=lambda r: (r["page"], r["system"], r["staff"], r["cell"]))

    notes, cannot = [], list(not_kept)
    commits = sorted({man["slices"][n]["commit"] for n, _p, _g in todo})
    dates = sorted({man["slices"][n]["date"][:10] for n, _p, _g in todo})
    notes.append("  read on tree %s, %s" % (", ".join(c[:9] for c in commits), ", ".join(dates)))
    if commit:
        notes.append("  base: main's commit %s%s" % (commit[:9], "; this tree decides with the same code" if same else ""))
        if not same:
            only_read, both = read_only_changes(changed_nodes(commit))
            if only_read:
                cannot.append("this branch changes code only the page read runs (%s%s): nothing here runs it -- NEEDS A REAL READ"
                              % (", ".join(only_read[:4]), " ..." if len(only_read) > 4 else ""))
            if both:
                notes.append("  this branch changes code the page read also runs (%s%s): its effect on what is READ is not seen here"
                             % (", ".join(both[:4]), " ..." if len(both) > 4 else ""))
    if where_it_fires:
        pages_of = lambda n: "%s p%s" % (SHORT[SLICES[n][0]], ",".join(map(str, next(g for m, _p, g in todo if m == n))))  # noqa: E731
        if not (mode == "switches" and same and flipped):
            notes.append("  --where-it-fires: %s, so nothing can be shown unaffected -- every page asked for was decided"
                         % ("no switch was flipped" if not flipped else "this tree's code differs from the base commit's"))
        elif not skipped:
            notes.append("  --where-it-fires: no slice can be shown unaffected by the switch -- every page asked for was decided")
        for n, why in sorted(skipped.items()):
            notes.append("  NOT DECIDED with the switch flipped: %s (%s: its file is the base file)" % (pages_of(n), why))
    missing = sorted({f for p in plans.values() for f in p["missing"]})
    for f, value in named.items():
        now = states.get(f) == "ON"
        if (same or mode == "kept") and states.get(f) in ("ON", "OFF") and _on(value, now) == now:
            cannot.append("%s is already %s by default: this run compares it with itself (use --%s)" % (f, states[f], "off" if now else "on"))
            continue
        if f not in gswitch:
            continue
        files = ", ".join(pathlib.PurePosixPath(x).name for x in gswitch[f])
        keys = ["%s.%s.json.gz" % (f, n) for n, _p, _g in todo]
        if f not in OVERLAYS or any(k not in man["overlays"] for k in keys):
            cannot.append("%s has a GATHER part (%s): it changes what is read off the page -- NEEDS A REAL READ of the pages it touches"
                          % (f, files))
            continue
        src = sorted({man["overlays"][k]["commit"][:9] for k in keys})
        ch = changed_since(man["overlays"][keys[0]]["commit"], gswitch[f])
        notes.append("  %s is a GATHER switch: judged with the rows a real read of it saved (tree %s)%s" % (
            f, ", ".join(src), "; its reader file changed since -- if you changed the reader, read the page" if ch else ""))
    more = sorted((plate, pg) for plate, pg in truth if plate in ANSWERED and pg not in ANSWERED[plate])
    if more:
        notes.append("  he has answered page(s) this command does not hold yet: %s" % ", ".join("%s p%d" % m for m in more))
    swapped = sorted(f for f in overlay_used if f not in named)
    if swapped:
        notes.append("  GATHER switches set differently today than at the read, judged with rows a real read saved: %s" % ", ".join(swapped))
    other = [f for f in missing if f not in named]
    if other:
        notes.append("  %d GATHER switch(es) are set differently today than when these pages were read; what they would add on the page "
                     "is NOT in this answer (both arms alike): %s%s" % (len(other), ", ".join(other[:4]), " ..." if len(other) > 4 else ""))
    gfiles = set()
    for c in commits:
        ch = changed_since(c)
        if ch is None:
            notes.append("  tree %s is not in this clone: cannot tell which GATHER files changed since" % c[:9])
            continue
        gfiles |= set(ch) & gather_code
    if gfiles:
        notes.append("  %d file(s) holding GATHER code differ from the read's tree; a change of yours in what is READ OFF THE PAGE is not seen here"
                     % len(gfiles))

    secs = [results[i[0]]["seconds"] for i in by_key.values() if results[i[0]].get("ok")]
    peaks = [r.get("peak_gb", 0) for r in results.values() if r.get("ok")]
    stale = newer_gather_switches([states] + ([bstates] if bstates else []), gswitch, man, [n for n, _p, _g in todo])
    out = dict(
        stale=stale_lines(stale, man, accept_stale), accept_stale=accept_stale,
        meter_lines=meters + (["bar rests of his on bars with no meter, written as a plain whole rest (NOT JUDGED, not a reading fault): base %d -> changed %d"
                               % (no_meter["off"], no_meter["on"])] if any(no_meter.values()) else []),
        keep=str(keep), mode=mode,
        base_label=("main %s, its defaults" % commit[:9] if commit else "the files the kept read wrote"),
        skipped=sorted(skipped),
        changed_label=("this tree plus " + " ".join(["--on " + f for f in on] + ["--off " + f for f in off]) if named
                       else "this tree and its defaults (no --on/--off: a code change)"),
        notes=notes, plates=plates, cannot=cannot, failed=failed, moved=moved, files_differ=differ, slices=nslices,
        seconds=time.time() - t0,
        timing="switches %.0f s; re-deciding %.0f s with %d processes, %d slice runs of %.0f s on average, %d from cache; scoring %.0f s; "
               "largest process %.1f GB" % (t_plan, t_decide, jobs, len(secs), sum(secs) / max(1, len(secs)),
                                             sum(1 for r in results.values() if r.get("cached")), time.time() - t2, max(peaks, default=0)),
        decided=len(secs),
        overlays={k: sorted(v) for k, v in overlay_used.items()},
    )
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.omr.staged.does_it_work", description=__doc__.split("\n")[0])
    ap.add_argument("--on", action="append", default=[], metavar="OMR_X", nargs="+")
    ap.add_argument("--off", action="append", default=[], metavar="OMR_Y", nargs="+")
    ap.add_argument("--pages", default="all")
    ap.add_argument("--keep", help="a kept-gather directory (default: the one library/_answered-pages-gather/CURRENT names)")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--base", help="the commit the base arm is decided from (default: where this branch left origin/main); "
                                   "`read` = the kept read's own files")
    ap.add_argument("--where-it-fires", action="store_true", help="skip the slices the flipped switch provably cannot change")
    ap.add_argument("--accept-stale", action="store_true",
                    help="end CLEAN although a GATHER reader switched on since the read (the warning still prints)")
    ap.add_argument("--any-load", action="store_true", help="start although the machine is busy")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--refresh", metavar="READ_DIR", help="keep the gathers of a finished page read")
    ap.add_argument("--child", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.child:
        return _child(a.child)
    if a.refresh:
        check_load(a.any_load)
        print("kept gather now at %s" % refresh(pathlib.Path(a.refresh), a.keep))
        return 0
    flat = lambda xs: [f for x in xs for f in x]      # noqa: E731
    on, off = flat(a.on), flat(a.off)
    if set(on) & set(off):
        raise SystemExit("the same switch in --on and --off")
    out = run(on, off, a.pages, a.keep, a.jobs, not a.no_cache, a.any_load, base=a.base, where_it_fires=a.where_it_fires,
              accept_stale=a.accept_stale)
    if a.json:
        out["verdict"] = verdict(out)
        print(json.dumps(out, indent=1, default=str))
    else:
        print("\n".join(render(out)))
    return exit_code(out)


if __name__ == "__main__":
    sys.exit(main())
