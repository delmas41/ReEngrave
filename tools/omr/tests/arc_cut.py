"""Test helper (ROADMAP 2.726, 2.728): the page arc pass over a small cut of a real, decided log (`benchmarks/arc-with-its-neighbours-2726/build_fixture.py`)."""
import os

from tools.omr.staged import adjudicate as A
from tools.omr.staged import adjudicators as _registered  # noqa: F401  (fills `A.REGISTRY`)
from tools.omr.staged import record as R
from tools.omr.staged.record import Q


def load_cut(rows):
    """The cut's rows as a `Log`, ids kept: `["o"|"a"|"v", id, subject, quantity, ...]`."""
    log = R.Log()
    for r in rows:
        kind, rid, sub, q = r[0], r[1], R.Subject.from_key(r[2]), r[3]
        if kind == "o":
            log._obs[rid] = R.Observation(id=rid, subject=sub, quantity=q, value=r[4], reader=r[5], frame=r[6], score=r[7], detail=r[8])
        elif kind == "a":
            log._abs[rid] = R.Abstention(id=rid, subject=sub, quantity=q, reader=r[4], frame=r[5], reason=r[6], detail=r[7])
        else:
            log._vrd[rid] = R.Verdict(id=rid, subject=sub, quantity=q, outcome=R.Outcome(r[4]), value=r[5], decider=r[6], reason=r[7], detail=r[8],
                                      candidates=tuple(R.Candidate(**c) for c in r[9]))
        log._index(q, sub, rid)
        log._n = max(log._n, int(rid.split(":")[1]))
    return log


def bind(log, page, env):
    """`adjudicate_page_arc_binding` on this log with only these lane switches on (every other one set to 0, since most are ON unset):
    its `detail["runs"]`."""
    from tools.omr.staged import arc_whole_curve as W
    from tools.omr.staged import arc_named_after as A2
    from tools.omr.staged import arc_with_its_neighbours as N
    from tools.omr.staged import chord_tie_pair as CTP
    names = (N.ENV_WHOSE_NOTES, N.ENV_PAIR, N.ENV_CHANGED_SIGN, W.ENV_PIECES, W.ENV_TIP, W.ENV_ONE_END, W.ENV_OUTER, A2.ENV, CTP.ENV_HELD)
    was = {k: os.environ.pop(k, None) for k in names}
    os.environ.update(dict({k: "0" for k in names}, **env))
    try:
        spec = A.REGISTRY[Q.PAGE_ARC_BINDING]
        return spec.fn(A.Evidence(log, R.Subject(R.Kind.PAGE, page), spec)).detail["runs"]
    finally:
        for k in names:
            os.environ.pop(k, None)
            if was[k] is not None:
                os.environ[k] = was[k]
