"""ROADMAP 2.378 stage 6b -- ONE MARK READ TWICE, told apart from TWO DIFFERENT MARKS meeting (STAGED; test tooling: reading only).

    python3 -m tools.omr.staged.claim_order_marks [BENCH_DIR] [--plant NAME=MARK ...]     # the stage-6 design's section 2 count, from saved settle dumps

Rule, as a musician says it: each mark has one reader that takes its ink; a second reading of the same mark is a witness that agrees or disagrees, and is counted.
NEVER: a witness overturns the reader of record; two DIFFERENT marks are merged.

CAUSE this answers: about a third of a page's ink is ONE mark read twice (the detector's box and our reader of one notehead, slur, letter or key accidental), and they
agree, so a bench move between them changes nothing; the bench and the readout could not tell that from two different marks meeting, so the real contention was hidden.

This module files no row, decides nothing and changes no byte of any file: it classifies the CANDIDATES a page settle dump already lists (`claim_order_bench.settle_dump`:
`{page stroke: [state, family, owners, by, row_ids, candidates]}`, each candidate naming its `claimant` or else its `family`), by `claim_order.same_mark`.
"""
from __future__ import annotations

import collections
import itertools
import json
import os
import re
import sys
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import claim_order as CO

ONE = "one mark read twice"
TWO = "two different marks"
DEFAULT_BENCH = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/loving-hellman-5d6a6a/out/claim-order-bench/gap-sweep"


def claimants_of(entry: Sequence[Any]) -> List[str]:
    """The claimants standing on one page stroke of a settle dump entry, in the order the candidates list them (a candidate with no claimant stands as its family)."""
    seen: List[str] = []
    for c in entry[5] if len(entry) > 5 else ():
        cl = c.get("claimant") or c.get("family")
        if cl and cl not in seen:
            seen.append(cl)
    return seen


def kind_of(claimants: Sequence[str], marks: Optional[Dict[str, str]] = None) -> Optional[str]:
    """None = fewer than two claimants (nobody meets); ONE = every pair reads one mark (a reading and its witnesses); TWO = at least one pair of different marks."""
    cs = sorted(set(claimants))
    if len(cs) < 2:
        return None
    return ONE if all(CO.same_mark(a, b, marks) for a, b in itertools.combinations(cs, 2)) else TWO


def meetings(page_strokes: Dict[str, Sequence[Any]], marks: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Where two or more claimants meet on a page stroke of one settle dump, split by ONE MARK READ TWICE / TWO DIFFERENT MARKS: strokes, of them contested (the settle
    left the stroke open) and refused, and, for the witnesses, how many stood open (`disagree`) and how many the settle gave to one owner (`agree`). Pure."""
    out: Dict[str, Any] = {k: dict(strokes=0, contested=0, refused=0, agree=0, disagree=0, by_pair=collections.Counter(), contested_by_pair=collections.Counter())
                           for k in (ONE, TWO)}
    for entry in page_strokes.values():
        cs = claimants_of(entry)
        kind = kind_of(cs, marks)
        if kind is None:
            continue
        o, state = out[kind], entry[0]
        o["strokes"] += 1
        o["contested"] += state == "contested"
        o["refused"] += state == "refused_claims"
        o["agree"] += state in ("decided", "merged")
        o["disagree"] += state in ("contested", "refused_claims")
        pair = "|".join(sorted(set(cs)))
        o["by_pair"][pair] += 1
        if state == "contested":
            o["contested_by_pair"][pair] += 1
    return out


def owner_swap_kinds(frm: str, to: str, marks: Optional[Dict[str, str]] = None) -> str:
    """One changed owner `frm -> to` (names from `claim_order_bench._who`): ONE when both are claimants reading one mark (the ink passed between a reading and its witness),
    TWO when two different marks, `state` when either side is a state (contested / unclaimed / absent) and not a claimant."""
    names = set(CO.NAMES)
    a, b = frm.split(" (")[0], to.split(" (")[0]
    if a not in names and a not in CO.FAMILY_MARKS or b not in names and b not in CO.FAMILY_MARKS:
        return "state"
    if a == b:
        return ONE
    return ONE if CO.same_mark(a, b, marks) else TWO


def summarize_owner_changes(own: Dict[str, Any], marks: Optional[Dict[str, str]] = None) -> Dict[str, int]:
    """`claim_order_bench.owner_changes`' `pairs` (`"a -> b": n`) counted by `owner_swap_kinds`."""
    c: Dict[str, int] = {ONE: 0, TWO: 0, "state": 0}
    for k, n in (own.get("pairs") or {}).items():
        frm, _, to = k.partition(" -> ")
        c[owner_swap_kinds(frm, to, marks)] += n
    return c


def meetings_line(m: Dict[str, Any]) -> List[str]:
    """The two printed lines of the bench and the tools that read a dump."""
    L = []
    for k in (ONE, TWO):
        o = m[k]
        extra = ("; witnesses settled to one owner %d, left open or refused %d" % (o["agree"], o["disagree"])) if k == ONE else ""
        L.append("  %-20s %d page strokes (contested %d, refused %d)%s" % (k + ":", o["strokes"], o["contested"], o["refused"], extra))
    return L


def page_dirs(bench: str) -> List[Tuple[str, int, str]]:
    out = []
    for name in sorted(os.listdir(bench)):
        mm = re.fullmatch(r"(brahms|litolff)\.p(\d+)", name)
        p = os.path.join(bench, name, "default", name + ".settle.json")
        if mm and os.path.exists(p):
            out.append((mm.group(1), int(mm.group(2)), p))
    return out


def count_dumps(bench: str, marks: Optional[Dict[str, str]] = None) -> Dict[str, Dict[str, Any]]:
    """`{plate: meetings}` summed over the saved default-order settle dumps of `bench` (the stage-6 design's section 2, in strokes)."""
    tot: Dict[str, Dict[str, Any]] = {}
    for plate, _page, path in page_dirs(bench):
        m = meetings(json.load(open(path))["page_strokes"], marks)
        t = tot.setdefault(plate, {k: dict(strokes=0, contested=0, refused=0, agree=0, disagree=0, by_pair=collections.Counter(), contested_by_pair=collections.Counter())
                                   for k in (ONE, TWO)})
        for k in (ONE, TWO):
            for f in ("strokes", "contested", "refused", "agree", "disagree"):
                t[k][f] += m[k][f]
            t[k]["by_pair"].update(m[k]["by_pair"])
            t[k]["contested_by_pair"].update(m[k]["contested_by_pair"])
    return tot


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    plant: Dict[str, str] = {}
    paths = []
    i = 0
    while i < len(argv):
        if argv[i] == "--plant":
            n, _, m = argv[i + 1].partition("=")
            plant[n] = m
            i += 2
        else:
            paths.append(argv[i])
            i += 1
    bench = paths[0] if paths else DEFAULT_BENCH
    tot = count_dumps(bench, plant or None)
    if not tot:
        print("no saved default settle dumps under", bench)
        return 2
    for plate, m in sorted(tot.items()):
        print("%s%s" % (plate, ("  (PLANTED grouping: %s)" % plant) if plant else ""))
        for ln in meetings_line(m):
            print(ln)
        top = m[TWO]["contested_by_pair"].most_common(3)
        print("  contested, different marks, biggest pairs: " + ("; ".join("%s %d" % (k.replace("|", " x "), n) for k, n in top) or "-"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
