"""ROADMAP 2.378 stage 3 -- THE BENCH: replay ONE saved page under two claim orders and say what changed.

    python3 -m tools.omr.staged.claim_order bench PLATE PAGE [--order default|FILE ...] [--move NAME (--before|--after) OTHER] [--out DIR]
    python3 -m tools.omr.staged.claim_order_bench ...                       # the same command

    python3 -m tools.omr.staged.claim_order bench brahms 8 --move barline --before meter_box
    python3 -m tools.omr.staged.claim_order bench litolff 2 --move hairpin --before arc --move word --before arc

Sean (2026-12-01): "what we need is the ability to have everything access the information and read it and then be able to move them around to see which order
they should be in". Stage 1 wrote the order as one list (`claim_order.CLAIM_ORDER`); stage 2 made the ownership settle take its rank from it (`OMR_CLAIM_ORDER_FILE`
hands it another); this is the tool that MOVES THEM AROUND.

PATH: STAGED ADJUDICATE -> EXPORT, from the saved GATHER rows of one page (`library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>`). It replays the OWNERSHIP
order only -- how the settle ranks the claims that stand on one piece of ink -- NOT the reading order (which reader runs before which: GATHER, stage 6). It files no
row of the product, decides nothing, changes no default (`reach.NOT_A_STAGE`). TEST TOOLING ONLY.

WHAT IT DOES. For each order (`default` = `CLAIM_ORDER` as written, or a JSON list of claimant names, or the default with one claimant MOVED), ONE fresh process
(`_replay`) rebuilds the page's GATHER rows, dumps the stroke owner's page settle (every page stroke's state / family / owners), re-adjudicates through EXPORT
(`pipeline.decide`, `export.to_musicxml`, every note stamped with its glyph key) and writes the file, the page boxes, the re-adjudicated record and a slice of it
under OUTDIR/<order>/. The process sets `OMR_CLAIM_ORDER_FILE` for itself and REFUSES to run if the order that reached the settle is not the one asked for. Then each
order is compared with the FIRST, from those files only:

  1 the WRITTEN file, matched by place (`lane_report.parse_symbols` + `diff_arms`, the one shared diff; CLAUDE section 6: by place, never by box id): marks gained,
    lost, changed, by kind, with the place of each (page, system, staff, bar) up to a cap;
  2 Sean's judged marks on the page (`judged` through `lane_report.judged_moves`): right->wrong, right->lost, wrong->right, unwritten->wrong / right. A page none of
    his marks are on says so; that is never agreement;
  3 Sean's answered CLAIM tiles on the page (`judged_claims.replay` over the re-adjudicated record): agrees -> contradicts and the other moves; none on the page says so;
  4 which pieces of ink changed owner (the stroke owner's page settle), counted by (from -> to);
  5 the time each order took.

`summary.json` beside the outputs carries all of it.

WHAT IT CANNOT DO YET: change which reader runs first (the gather call order, stage 6); a claimant's rank under a flag that is OFF still means nothing. A moved
claimant changes the rank of its candidate claims in the settle and the "earlier tier" of the one consult (`ink_consult.held_by_earlier`); nothing else reads the order.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import pathlib
import re
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

#: ROADMAP 2.378 stage 6j: an instrument (test tooling, `reach.NOT_A_STAGE`) names detail keys to count them and reads none for a decision; `wiring`'s DETAIL question must not read a mention
#: here as a consumer (its output file name `<stem>.gate.json` closed `Q.DIRECTION_WORD.gate` by a substring, and the check read STALE instead of OPEN).
DERIVED_CHECK = True

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT_ROOT = ROOT / "out" / "claim-order-bench"
SLICES = pathlib.Path(os.environ.get("BENCH_SLICES") or "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")   # 6h: the replay names its own root
ENV_EXPECT = "BENCH_EXPECT_ORDER"     # the names the parent asked for, handed to the child so it can refuse if the settle was given another order
CAP = 8                               # places printed per kind of change


class BenchError(ValueError):
    """A request the bench refuses, in plain words (printed without a traceback)."""


# ── 1. orders (pure) ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def default_names() -> List[str]:
    from . import claim_order as CO
    return list(CO.NAMES)


def check_names(names: Any, where: str) -> List[str]:
    """`names` is a claim order the settle can take: every claimant of `CLAIM_ORDER` exactly once. Refuses in plain words, never half-reads."""
    from . import claim_order as CO
    if isinstance(names, dict):
        names = names.get("order")
    if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
        raise BenchError("%s: expected a JSON list of claimant names (or {\"order\": [...]})" % where)
    known = list(CO.NAMES)
    bad = [n for n in names if n not in known]
    if bad:
        raise BenchError("%s names %s, which %s not a claimant. The claimants are: %s." % (
            where, ", ".join(repr(n) for n in bad), "is" if len(bad) == 1 else "are", ", ".join(known)))
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        raise BenchError("%s lists %s more than once; every claimant stands exactly once." % (where, ", ".join(repr(n) for n in dup)))
    miss = [n for n in known if n not in names]
    if miss:
        raise BenchError("%s leaves out %s; every claimant stands exactly once (`claim_order list` prints them)." % (where, ", ".join(repr(n) for n in miss)))
    return list(names)


def load_spec(spec: str) -> Tuple[str, List[str]]:
    """`default` or the path of a JSON order file -> (label, names)."""
    if spec == "default":
        return "default", default_names()
    p = pathlib.Path(spec)
    if not p.is_file():
        raise BenchError("order %r: no such file (an order is `default` or a JSON file of claimant names)" % spec)
    try:
        data = json.loads(p.read_text())
    except ValueError as e:
        raise BenchError("order file %s is not JSON: %s" % (spec, e))
    return p.stem, check_names(data, "order file %s" % spec)


def move(names: Sequence[str], name: str, *, before: Optional[str] = None, after: Optional[str] = None) -> List[str]:
    """`names` with `name` taken out and put just before / after `other` -- the one-line edit the bench exists for. Pure."""
    names = check_names(list(names), "the order")
    other = before or after
    if (before is None) == (after is None):
        raise BenchError("a move says --before OTHER or --after OTHER, one of them")
    for n in (name, other):
        if n not in names:
            check_names(names + [n], "the move")             # raises with the unknown name and the list of claimants
    if name == other:
        raise BenchError("%r cannot be moved before / after itself" % name)
    out = [n for n in names if n != name]
    i = out.index(other)
    out.insert(i if before is not None else i + 1, name)
    return out


def slug(s: str) -> str:
    return re.sub(r"[^0-9A-Za-z]+", "-", s).strip("-")[:60] or "order"


# ── 2. what changed (pure, on the files the child wrote) ─────────────────────────────────────────────────────────────────────────────────────

_GLYPH = re.compile(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)$")


def place_words(rg: Optional[str], page: Any = None) -> str:
    """`glyph/8/1/5/9/3` -> "page 8, system 1, staff 5, bar 9" (the cell is the bar of that staff on that system)."""
    m = _GLYPH.match(rg or "")
    if not m:
        return "page %s (no place in the file)" % page if page is not None else "(no place in the file)"
    p, s, st, c, _n = m.groups()
    return "page %s, system %s, staff %s, bar %s" % (p, s, st, c)


def written_changes(xml_a: str, boxes_a: Dict[str, dict], xml_b: str, boxes_b: Dict[str, dict], unit: float) -> Dict[str, Any]:
    """What the written file B gained / lost / changed against A, by place: `lane_report.parse_symbols` + `diff_arms` (the one shared diff), flattened for printing.
    `unit` is the staff space in page pixels (the plate's), the position tolerance of the diff's second pairing round is half of it."""
    from . import lane_report as LR
    a = LR.parse_symbols(xml_a, boxes_a)
    b = LR.parse_symbols(xml_b, boxes_b)
    d = LR.diff_arms(a, b, tol=0.5 * unit)
    rows = []
    for c in d["changes"]:
        rows.append(dict(kind=c["kind"], side=c["side"], value=c.get("value"), was=c.get("was"), rg=c.get("rg"), page=c.get("page"),
                         place=place_words(c.get("rg"), c.get("page"))))
    return dict(counts=d["counts"], changes=rows, hosts=list(d["hosts"]), paired=d["paired"], line=LR.format_counts(d["counts"]),
                hosts_a=a["hosts"], hosts_b=b["hosts"], n_changes=len(rows))


def _who(entry: Sequence[Any]) -> str:
    """Who stands on a page stroke in a settle dump entry `[state, family, owners, by, row_ids, candidates]`: the claimant of the winner where the candidate carries
    its name, else the owner's family; a stroke nobody owns is its state (contested, unclaimed, ...)."""
    state, family, owners = entry[0], entry[1], entry[2]
    if state not in ("decided", "merged") or not family:
        return str(state)
    for c in entry[5] if len(entry) > 5 else ():
        if c.get("key") in set(owners or ()) and c.get("claimant"):
            return str(c["claimant"])
    return str(family)


def owner_changes(a_page: Dict[str, Any], b_page: Dict[str, Any]) -> Dict[str, Any]:
    """The page strokes whose (state, family, owners) differ between two settle dumps (`{page stroke: [state, family, owners, by, row_ids, candidates]}`), counted by
    `from -> to` (the claimant that owned it, or what it was left as). Pure."""
    pairs: Dict[str, List[str]] = collections.defaultdict(list)
    rows = []
    for k in sorted(set(a_page) | set(b_page), key=lambda x: (len(str(x)), str(x))):
        x, y = a_page.get(k), b_page.get(k)
        if x is not None and y is not None and (x[0], x[1], tuple(x[2])) == (y[0], y[1], tuple(y[2])):
            continue
        fr, to = (_who(x) if x is not None else "absent"), (_who(y) if y is not None else "absent")
        if fr == to and x is not None and y is not None:           # the same claimant either side: say what differed (which boxes of it own the stroke)
            fr, to = "%s (%d owners)" % (fr, len(x[2])), "%s (%d owners)" % (to, len(y[2]))
        pairs["%s -> %s" % (fr, to)].append(str(k))
        rows.append(dict(stroke=str(k), frm=fr, to=to))
    return dict(n=len(rows), of=len(set(a_page) | set(b_page)), pairs={k: len(v) for k, v in sorted(pairs.items())}, strokes=rows)


def claim_moves(base: Sequence[dict], other: Sequence[dict]) -> Dict[str, Any]:
    """Sean's answered CLAIM tiles (`judged_claims`): per tile id, the verdict under the first order against the verdict under the other. `right->wrong` = agrees ->
    contradicts; `right->lost` = agrees -> unclaimed / cannot tell; `wrong->right` = anything else -> agrees. Never counts `cannot_tell` as agreement."""
    o = {r["id"]: r for r in other}
    out: Dict[str, List[dict]] = {"right_wrong": [], "right_lost": [], "wrong_right": [], "other": []}
    n = 0
    for r in base:
        s = o.get(r["id"])
        if s is None:
            continue
        if r["verdict"] != "cannot_tell" or s["verdict"] != "cannot_tell":
            n += 1
        if r["verdict"] == s["verdict"]:
            continue
        row = dict(id=r["id"], kind=r.get("kind"), words=r.get("words"), was=r["verdict"], now=s["verdict"])
        if r["verdict"] == "agrees" and s["verdict"] == "contradicts":
            out["right_wrong"].append(row)
        elif r["verdict"] == "agrees":
            out["right_lost"].append(row)
        elif s["verdict"] == "agrees":
            out["wrong_right"].append(row)
        else:
            out["other"].append(row)
    return dict(scored=n, **out)


# ── 3. the replay of ONE order, in its own process ───────────────────────────────────────────────────────────────────────────────────────

def settle_dump(log: Any, page: int) -> Dict[str, Any]:
    """The stroke owner's two settles for every cell of `page` on a log of GATHER rows alone (as `benchmarks/claim-order-2026-12/stage2_settle_dump.py`, which
    this carries: the one implementation; that script stays as the frozen stage-2 copy that runs on a tree without this module): `cells` (each cell's own settle)
    and `page_strokes` (the page's one settle, `_page_ledger`), per stroke `[state, family, owners, by, row_ids, candidates]`."""
    from . import adjudicators  # noqa: F401
    from . import stroke_owner as SO
    from .adjudicate import REGISTRY, Evidence
    from .adjudicators import stroke_owner as A
    from .record import Kind, Q
    spec = REGISTRY[Q.STROKE_OWNER]

    def own(w: Any) -> list:
        return [w.state, w.family, list(w.owners), w.by, list(w.row_ids), [dict(c) for c in w.candidates]]

    cells = sorted({s.at(Kind.CELL) for s in log.subjects(Kind.GLYPH) if s.page == page and s.at(Kind.CELL) is not None}, key=lambda s: s.to_key())
    dump: Dict[str, Any] = {"page": page, "cells": {}, "page_strokes": {}}
    first = None
    for c in cells:
        ev = Evidence(log, c, spec)
        v = A._cell_view(ev, c)
        if v is None:
            continue
        v = A._settle_view(v, A.shape_vetoes(ev, c, v["inks"], v["claims"]) if SO.owner_shape_enabled() else None)
        dump["cells"][c.to_key()] = {str(o): own(w) for o, w in sorted(v["owned"].items())}
        first = first or c
    A.clear_page_memo()
    led = A._page_ledger(Evidence(log, first, spec), first) if first is not None else None
    if led is not None:
        dump["page_strokes"] = {str(o): own(w) for o, w in sorted(led["owned"].items())}
    A.clear_page_memo()
    return dump


def _replay(plate: str, page: int, out: pathlib.Path) -> None:
    """The child: ONE order (the one `OMR_CLAIM_ORDER_FILE` names, or the default), ONE page, ADJUDICATE -> EXPORT, files under `out`. Fresh process per order."""
    t0 = time.time()
    os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
    from . import claim_order as CO
    from . import export as E
    from . import lane_report as LR
    from .review import rerun as RR
    names = list(CO.ranking().names)
    if (CO.bracket_first_on() or CO.barline_first_on()) and not os.environ.get(CO.ENV_ORDER):      # 2.378 stage 6l: the barline-first flag likewise
        names = list(CO.NAMES)          # ROADMAP 2.378 stage 6c: under OMR_BRACKET_OWN_INK the settle's rank is the written list with the bracket right after the barline (production's order under the flag), asked for as the default
    want = os.environ.get(ENV_EXPECT)
    if want is not None and json.loads(want) != names:
        raise SystemExit("the order that reached the settle is not the order asked for: asked %s, settle has %s" % (want, names))
    sl = SLICES / plate / ("p%d" % page)
    if not sl.is_dir():
        have = sorted(int(p.name[1:]) for p in (SLICES / plate).glob("p[0-9]*"))
        raise SystemExit("no saved slice for %s page %d; pages saved: %s" % (plate, page, have))
    rec = LR.load_slices(sl)
    rec["verdicts"] = []
    boxes = {k: v for k, v in LR.glyph_boxes(rec["observations"]).items() if v["page"] == page}
    gate = None
    if os.environ.get("BENCH_GATE_COUNT") == "1":           # 2.378 stage 6h (claim_order_replay): count the ink-owner gate's answers, so a slice without `page_ink` is told, not read as "nothing claimed"
        from . import claim_order_replay as RP
        gate = RP.install_gate_counter()
    reread_report = None
    if os.environ.get("BENCH_REREAD") == "1":               # ROADMAP 2.378 stage 4b (claim_order_replay): the header pass re-read on the page, its rows replacing the slice's
        from . import claim_order_replay as RP
        rec, reread_report = RP.reread(rec, plate, page)
        pathlib.Path(str(out / ("%s.p%d" % (plate, page))) + ".reread.json").parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(str(out / ("%s.p%d" % (plate, page))) + ".reread.json").write_text(json.dumps(reread_report, indent=1, default=str))
    log0, _ = RR.rebuild_gather(rec)
    t1 = time.time()
    dump = settle_dump(log0, page)
    del log0
    log, _ = RR.rebuild_gather(rec)
    del rec
    RR.run_stages(log)
    result = {"record": log.to_json(), "summary": log.summary()}
    del log
    with LR.traced_export():
        xml, report = E.to_musicxml(result)
    out.mkdir(parents=True, exist_ok=True)
    stem = out / ("%s.p%d" % (plate, page))
    if gate is not None:
        pathlib.Path(str(stem) + ".gate.json").write_text(json.dumps(gate.counts()))
    pathlib.Path(str(stem) + ".musicxml").write_text(xml)
    pathlib.Path(str(stem) + ".boxes.json").write_text(json.dumps(boxes))
    pathlib.Path(str(stem) + ".settle.json").write_text(json.dumps(dump, sort_keys=True, indent=0, default=str))
    rj = result["record"]
    pathlib.Path(str(stem) + ".record.json").write_text(json.dumps({k: rj.get(k) or [] for k in ("observations", "abstentions", "verdicts")}, default=str))
    sdir = out / "slice"                                    # the re-adjudicated record as a slice, for the claim-tile replay (never the library's)
    sdir.mkdir(exist_ok=True)
    for kind in ("observations", "abstentions", "verdicts"):
        with open(sdir / ("%s.jsonl" % kind), "w") as fh:
            for it in rj.get(kind) or ():
                if kind == "verdicts" and it.get("quantity") != "stroke_owner":
                    continue
                fh.write(json.dumps(it, default=str) + "\n")
    (sdir / "stamp.json").write_text(json.dumps({"pages": [page], "mtime": int(time.time()), "size": 0}))
    t2 = time.time()
    claims: Dict[str, Any] = {"ran": False}
    try:
        from . import judged_claims as JC
        reg = JC.load_registry()
        mine = [t for t in reg["tiles"] if t["plate"] == plate and t["page"] == page]
        if not mine:
            claims = {"ran": True, "tiles": 0, "results": []}
        else:
            rep = JC.replay(str(sdir), doc=plate, pages=[page], log=lambda *a, **k: None)
            claims = {"ran": True, "tiles": len(mine), "results": [r for r in rep["results"]["base"] if r.get("page") == page]}
    except BaseException as e:                              # a replay that cannot run is reported as NOT RUN, never as agreement
        claims = {"ran": False, "why": "%s: %s" % (type(e).__name__, str(e)[:300])}
    pathlib.Path(str(stem) + ".claims.json").write_text(json.dumps(claims, default=str))
    import shutil
    shutil.rmtree(sdir, ignore_errors=True)                 # the slice was only the claim-tile replay's input
    pathlib.Path(str(stem) + ".env.json").write_text(json.dumps(
        {"order_names": names, "order_is_default": names == list(CO.NAMES),
         "env": {k: v for k, v in os.environ.items() if k.startswith("OMR_")},
         "seconds": round(time.time() - t0, 1), "seconds_to_gather": round(t1 - t0, 1), "seconds_claims": round(time.time() - t2, 1)}, default=str))
    print("%s p%d done %.0fs" % (plate, page, time.time() - t0))


def run_order(plate: str, page: int, label: str, names: Sequence[str], out: pathlib.Path, extra_env: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Run ONE order in a fresh process. The default order is the unset environment (production exactly); any other is a file in the run's directory."""
    d = out / label
    d.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["OMR_SURYA_KEEP_ALIVE"] = "0"
    env.pop("OMR_CLAIM_ORDER_FILE", None)
    env.pop("BENCH_REREAD", None)
    env.update(extra_env or {})                             # the replay's arms (claim_order_replay): BENCH_REREAD and the changed arm's flags
    default = list(names) == default_names()
    if not default:
        f = d / "order.json"
        f.write_text(json.dumps(list(names)))
        env["OMR_CLAIM_ORDER_FILE"] = str(f)
    (d / "order.names.json").write_text(json.dumps(list(names)))
    env[ENV_EXPECT] = json.dumps(list(names))
    t0 = time.time()
    p = subprocess.run([sys.executable, "-m", "tools.omr.staged.claim_order_bench", "_replay", plate, str(page), str(d)], cwd=str(ROOT), env=env,
                       capture_output=True, text=True)
    (d / "run.log").write_text(p.stdout + "\n--- stderr ---\n" + p.stderr)
    if p.returncode != 0:
        tail = (p.stderr.strip().splitlines() or ["(no message)"])[-1]
        raise BenchError("the replay of order %r failed (%s); log: %s" % (label, tail, d / "run.log"))
    stem = d / ("%s.p%d" % (plate, page))
    env_j = json.loads(pathlib.Path(str(stem) + ".env.json").read_text())
    return dict(label=label, dir=str(d), stem=str(stem), names=list(names), default=default, seconds_wall=round(time.time() - t0, 1), env=env_j)


# ── 4. compare, print ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def compare(plate: str, page: int, base: Dict[str, Any], other: Dict[str, Any]) -> Dict[str, Any]:
    """`other` against `base`, from the files the two children wrote."""
    from . import lane_report as LR
    rd = lambda s, ext: pathlib.Path(s["stem"] + ext)          # noqa: E731
    xa, xb = rd(base, ".musicxml").read_text(), rd(other, ".musicxml").read_text()
    ba, bb = json.loads(rd(base, ".boxes.json").read_text()), json.loads(rd(other, ".boxes.json").read_text())
    wr = written_changes(xa, ba, xb, bb, LR.PLATES[plate]["unit"])
    sa, sb = json.loads(rd(base, ".settle.json").read_text()), json.loads(rd(other, ".settle.json").read_text())
    own = owner_changes(sa["page_strokes"], sb["page_strokes"])
    j = LR.judged_moves(rd(base, ".record.json"), rd(other, ".record.json"), plate, wr["hosts_a"], wr["hosts_b"])
    judged = dict(scored=judged_on_page(plate, page), matched=j.get("matched"),
                  right_wrong=[_brief(r) for r in j.get("worse", ())], right_lost=[_brief(r) for r in j.get("lost", ())],
                  wrong_right=[_brief(r) for r in j.get("better", ())], unwritten_wrong=[_brief(r) for r in j.get("unwritten_wrong", ())],
                  unwritten_right=[_brief(r) for r in j.get("unwritten_right", ())], same_music=len(j.get("same_music", ())))
    ca, cb = json.loads(rd(base, ".claims.json").read_text()), json.loads(rd(other, ".claims.json").read_text())
    if ca.get("ran") and cb.get("ran"):
        claims = dict(ran=True, tiles=ca.get("tiles", 0), **claim_moves(ca["results"], cb["results"]))
    else:
        claims = dict(ran=False, why=ca.get("why") or cb.get("why"))
    for k in ("hosts_a", "hosts_b"):
        wr.pop(k, None)
    from . import claim_order_marks as MK                       # 2.378 stage 6b: one mark read twice, told apart from two different marks (a count of the dumps; decides nothing)
    own["by_marks"] = MK.summarize_owner_changes(own)
    return dict(base=base["label"], other=other["label"], written=wr, ink_owner=own, judged=judged, claims=claims,
                meetings=dict(base=MK.meetings(sa["page_strokes"]), other=MK.meetings(sb["page_strokes"])))


def judged_on_page(plate: str, page: int) -> int:
    """How many of Sean's answered marks about written notes sit on `page`: tiles of this plate whose glyph subject (or position) is on it. `compare_judged`'s own
    `scored` counts every tile whose status is not `not_found` in either record, a page's slice answers `abstained` for the rest of the book, so it is not this."""
    from . import judged as J
    idx = json.loads(J.INDEX_PATH.read_text())
    n = 0
    for r in idx["tiles"]:
        if r.get("followup") or r.get("doc") != plate or r.get("subject_kind") != "glyph":
            continue
        subs = r.get("subjects") or ([r["subject"]] if r.get("subject") else [])
        pl = J.row_place(r)
        pages = {int(x.split("/")[1]) for x in subs if x.startswith("glyph/") and x.split("/")[1].isdigit()} | ({pl[0]} if pl else set())
        n += 1 if page in pages else 0
    return n


def _brief(r: dict) -> dict:
    return {k: r.get(k) for k in ("item", "tile", "subject", "answer", "now", "blue") if k in r}


def render(plate: str, page: int, runs: Sequence[Dict[str, Any]], cmps: Sequence[Dict[str, Any]], cap: int = CAP) -> List[str]:
    """The bench's printed answer, small and plain."""
    L = ["claim-order bench: %s page %d (ownership order only; not the reading order)" % (plate, page)]
    for r in runs:
        L.append("  order %-34s %s   [%.0f s]" % (r["label"], describe(r["names"]), r["seconds_wall"]))
    for c in cmps:
        L.append("")
        L.append("%s  against  %s" % (c["other"], c["base"]))
        w = c["written"]
        L.append("  WRITTEN FILE: %s" % w["line"])
        by_kind: Dict[str, List[dict]] = collections.defaultdict(list)
        for ch in w["changes"]:
            by_kind[ch["kind"]].append(ch)
        for kind, rows in by_kind.items():
            for ch in rows[:cap]:
                what = "%s -> %s" % (ch["was"], ch["value"]) if ch["side"] == "changed" else (ch["value"] or "")
                L.append("    %-12s %-8s %s   %s   %s" % (kind, ch["side"], what, ch["place"], ch.get("rg") or ""))
            if len(rows) > cap:
                L.append("    %-12s ... and %d more (summary.json)" % (kind, len(rows) - cap))
        o = c["ink_owner"]
        L.append("  INK THAT CHANGED OWNER: %d of %d page strokes%s" % (o["n"], o["of"], "" if not o["pairs"] else "  (" + "; ".join(
            "%s: %d" % (k, n) for k, n in o["pairs"].items()) + ")"))
        bm = o.get("by_marks")
        if bm:                                                    # 2.378 stage 6b: of those, how many passed between ONE mark's readings and how many between two different marks
            L.append("    of them: between two readings of ONE mark %d, between two DIFFERENT marks %d, to or from a state (contested, unclaimed) %d" % (
                bm["one mark read twice"], bm["two different marks"], bm["state"]))
        mt = c.get("meetings")
        if mt:
            from . import claim_order_marks as MK
            for side in ("base", "other"):
                L.append("  PAGE STROKES WHERE CLAIMANTS MEET, %s:" % ("under " + c["base"] if side == "base" else "under " + c["other"]))
                L.extend("  " + ln for ln in MK.meetings_line(mt[side]))
        for s in o["strokes"][:cap]:
            L.append("    page stroke %-6s %s -> %s" % (s["stroke"], s["frm"], s["to"]))
        j = c["judged"]
        if not j["scored"]:
            L.append("  SEAN'S JUDGED MARKS: none of Sean's answered marks are on this page (nothing is agreed or disagreed)")
        else:
            L.append("  SEAN'S JUDGED MARKS: %d of his answered marks are on this page: right->wrong %d, right->lost %d, wrong->right %d, unwritten->wrong %d, unwritten->right %d" % (
                j["scored"], len(j["right_wrong"]), len(j["right_lost"]), len(j["wrong_right"]), len(j["unwritten_wrong"]), len(j["unwritten_right"])))
            for k in ("right_wrong", "right_lost", "wrong_right", "unwritten_wrong"):
                for r in j[k][:cap]:
                    L.append("    %s: item %s tile %s %s" % (k.replace("_", "->"), r.get("item"), r.get("tile"), r.get("subject")))
        k = c["claims"]
        if not k["ran"]:
            L.append("  SEAN'S CLAIM TILES: NOT RUN (%s)" % k.get("why"))
        elif not k["tiles"]:
            L.append("  SEAN'S CLAIM TILES: none of Sean's answered claim tiles are on this page (nothing is agreed or disagreed)")
        else:
            L.append("  SEAN'S CLAIM TILES: %d on this page: right->wrong %d, right->lost %d, wrong->right %d, other moves %d" % (
                k["tiles"], len(k["right_wrong"]), len(k["right_lost"]), len(k["wrong_right"]), len(k["other"])))
            for key in ("right_wrong", "right_lost", "wrong_right"):
                for r in k[key][:cap]:
                    L.append("    %s: %s (%s) %s -> %s" % (key.replace("_", "->"), r["id"], r.get("kind"), r["was"], r["now"]))
    return L


def describe(names: Sequence[str]) -> str:
    """An order in a few words: "the default", or the one claimant that stands elsewhere than in the default ("barline now stands before meter_box")."""
    d = default_names()
    n = list(names)
    if n == d:
        return "the default"
    best = None
    for x in n:
        if [m for m in n if m != x] == [m for m in d if m != x]:
            shift = abs(n.index(x) - d.index(x))
            if best is None or shift > best[0]:
                best = (shift, x)
    if best is None:
        return "a custom order (%d claimants stand elsewhere)" % sum(1 for i, m in enumerate(n) if d[i] != m)
    x = best[1]
    i = n.index(x)
    return "%s now stands %s" % (x, "first" if i == 0 else "just after %s" % n[i - 1]) + (", before %s" % n[i + 1] if i + 1 < len(n) else "")


# ── 5. the command ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def build_orders(order_specs: Sequence[str], moves: Sequence[Tuple[str, str, str]]) -> List[Tuple[str, List[str]]]:
    """The orders asked for, in the order asked: `--order` specs first, then one order per move group. Two or more orders; the first is the one the rest are
    compared with. `moves` = (name, 'before'|'after', other); consecutive moves are applied to ONE order, in the order given."""
    out: List[Tuple[str, List[str]]] = [load_spec(s) for s in order_specs]
    if moves:
        base_label, names = out[0] if out else ("default", default_names())
        for name, how, other in moves:
            names = move(names, name, **{how: other})
        label = "+".join("%s-%s-%s" % (n, h, o) for n, h, o in moves)
        out.append((slug(label), names))
    if not out:
        raise BenchError("give an order to compare: --order FILE, or --move NAME --before OTHER (the default is the first order unless --order says otherwise)")
    if len(out) == 1:
        d = ("default", default_names())
        if out[0][1] == d[1]:
            raise BenchError("one order and it is the default: nothing to compare. Give --move NAME --before OTHER or a second --order")
        out.insert(0, d)
    seen = set()
    final = []
    for label, names in out:
        base = label
        i = 2
        while label in seen:
            label = "%s_%d" % (base, i)
            i += 1
        seen.add(label)
        final.append((label, names))
    return final


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "_replay":
        _replay(argv[1], int(argv[2]), pathlib.Path(argv[3]))
        return 0
    ap = argparse.ArgumentParser(prog="claim_order bench", description="replay one saved page under claim orders and say what changed")
    ap.add_argument("plate", choices=sorted(("brahms", "litolff")))
    ap.add_argument("page", type=int)
    ap.add_argument("--order", action="append", default=[], help="default, or a JSON file of claimant names (repeat for several; the first is the one the rest are compared with)")
    ap.add_argument("--move", action="append", default=[], metavar="NAME", help="move this claimant ... (with --before / --after, in the order given; one order per run)")
    ap.add_argument("--before", action="append", default=[], metavar="OTHER")
    ap.add_argument("--after", action="append", default=[], metavar="OTHER")
    ap.add_argument("--out", default=None, help="directory for the outputs (default out/claim-order-bench/<plate>.p<N>/<stamp>)")
    ap.add_argument("--keep-records", action="store_true", help="keep each order's re-adjudicated record (about 200 MB a page)")
    ap.add_argument("--cap", type=int, default=CAP, help="places printed per kind of change")
    a = ap.parse_args(argv)
    try:
        if len(a.move) != len(a.before) + len(a.after):
            raise BenchError("each --move needs its own --before or --after")
        moves: List[Tuple[str, str, str]] = []
        bi, ai = iter(a.before), iter(a.after)
        # `--before` and `--after` pair with `--move` in command-line order
        pos = [i for i, x in enumerate(argv) if x in ("--before", "--after")]
        for name, i in zip(a.move, pos):
            moves.append((name, "before" if argv[i] == "--before" else "after", next(bi) if argv[i] == "--before" else next(ai)))
        orders = build_orders(a.order, moves)
        out = pathlib.Path(a.out) if a.out else OUT_ROOT / ("%s.p%d" % (a.plate, a.page)) / time.strftime("%Y%m%d-%H%M%S")
        out.mkdir(parents=True, exist_ok=True)
        runs = []
        for label, names in orders:                          # ONE page replay at a time, never in parallel (one shared machine)
            runs.append(run_order(a.plate, a.page, label, names, out))
        cmps = [compare(a.plate, a.page, runs[0], r) for r in runs[1:]]
        if not a.keep_records:                               # the re-adjudicated records are ~200 MB a page; the files the comparison read stay
            for r in runs:
                pathlib.Path(r["stem"] + ".record.json").unlink(missing_ok=True)
    except BenchError as e:
        print("bench refused: %s" % e, file=sys.stderr)
        return 2
    lines = render(a.plate, a.page, runs, cmps, a.cap)
    (out / "summary.txt").write_text("\n".join(lines) + "\n")
    (out / "summary.json").write_text(json.dumps(dict(plate=a.plate, page=a.page, runs=runs, comparisons=cmps), indent=1, default=str))
    print("\n".join(lines))
    print("\noutputs: %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
