"""ROADMAP 2.726: cut the REAL staves of a judged case out of a decided log, for `tools/omr/tests/test_arc_with_its_neighbours_2_726.py`.

    build_fixture.py LOGDIR OUT.json.gz

LOGDIR holds `NAME.pkl`: the log of a saved read as it stood when `adjudicate_page_arc_binding` was asked (GATHER rows plus every verdict decided before it).
Each cut keeps, of the quantities that decision `wants`, the rows of the named staves and the page's strokes, claims and arc runs round them; it is refused unless the
page pass over the CUT files the named runs exactly as over the WHOLE page, with the switch unset and with it on.
"""
import dataclasses
import gc
import gzip
import json
import os
import pickle
import sys

from tools.omr.staged import adjudicate as A
from tools.omr.staged import arc_with_its_neighbours as N
from tools.omr.staged import record as R
from tools.omr.staged.record import Q
from tools.omr.tests.arc_cut import bind, load_cut

W, P, S = N.ENV_WHOSE_NOTES, N.ENV_PAIR, N.ENV_CHANGED_SIGN
#: name: (read, page, staves, run ordinals watched, switch, where, what his truth or the print says)
CASES = {
    "whose_timpani_bassoon_p14": ("bra14", 14, ["1/6", "1/7"], [24, 67], W, "Brahms p14 bars 273, 277", "his slurs; ours had them on the staff above"),
    "whose_one_end_only_p4": ("bra4", 4, None, None, W, "Brahms p4", "a tip at another staff's note, the other end at none"),
    "pair_flutes_p1": ("bra11925", 1, ["0/0"], [139, 142, 160, 163, 171, 172], P, "Brahms p1 Flute bar 11", "his four slurs; the tie inside stays a tie"),
    "pair_bassoons_p2": ("lit12", 2, ["1/2"], [37, 39, 73, 75], P, "Litolff p2 Bassoons bar 71", "his two slurs"),
    "sign_flute_p25": ("bra11925", 25, ["0/0", "1/0"], [18, 118], S, "Brahms p25 Flute bars 481-482, a system break", "his slur, D-flat to D"),
    "sign_horn_p25": ("bra11925", 25, ["1/5"], [89], S, "Brahms p25 Horn bars 490-491", "his slur"),
    "sign_repeats_p1": ("bra11925", 1, ["0/1", "1/1"], [209], S, "Brahms p1 Oboe, a system break", "his tie: the flat is only printed again"),
}


def near(b, area, m):
    return b[0] < area[2] + m and b[2] > area[0] - m and b[1] < area[3] + m and b[3] > area[1] - m


def cut(log, page, staves, ordinals):
    want = set(A.REGISTRY[Q.PAGE_ARC_BINDING].wants)
    keys = ["staff/%d/%s" % (page, s) for s in staves]
    glyph = tuple("%d/%s/" % (page, s) for s in staves)
    mine = lambda k: k in keys or k == "document" or k.split("/", 1)[-1].startswith(glyph) or k in {"system/" + x.split("/", 1)[1].rsplit("/", 1)[0] for x in keys}          # noqa: E731
    boxes = [r.detail["bbox_page_px"] for k in keys for r in log.rows(Q.GLYPH_BOX, R.Subject.from_key(k), scope=R.Scope.SELF_AND_DESCENDANTS) if (r.detail or {}).get("bbox_page_px")]
    area = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
    out, pk = [], "page/%d" % page
    for r in log.all_rows():
        k = r.subject.to_key()
        if r.quantity not in want:
            continue
        d = dict(getattr(r, "detail", None) or {})
        if k == pk:
            if r.quantity == Q.PAGE_ARC and r.id in log._obs and r.value == "run" and not (list(d.get("staff") or ()) in [[int(v) for v in s.split("/")] for s in staves] or d.get("ordinal") in ordinals):
                continue
            b = next((x for x in (d.get("bbox_page_px"), d.get("oval"), getattr(r, "value", None))
                      if isinstance(x, (list, tuple)) and len(x) == 4 and all(isinstance(v, (int, float)) for v in x)), None)
            if b and not near(b, area, 40):
                continue
        elif not mine(k):
            continue
        if r.id in log._vrd:
            out.append(["v", r.id, k, r.quantity, r.outcome.value, r.value, r.decider, r.reason, d, [dataclasses.asdict(c) for c in r.candidates]])
        elif r.id in log._abs:
            out.append(["a", r.id, k, r.quantity, r.reader, r.frame, r.reason, d])
        else:
            out.append(["o", r.id, k, r.quantity, r.value, r.reader, r.frame, r.score, d])
    return out


def seen(e):
    return {k: v for k, v in e.items() if k in ("status", "kind", "why", "home", "start", "stop", "rule", N.STAFF_KEY, N.PAIR_KEY, N.SIGN_KEY, "kind_evidence")}


def main(src, dst):
    out, name0, log = {}, None, None
    for name, (read, page, staves, ords, env, where, truth) in sorted(CASES.items(), key=lambda t: t[1][0]):
        if read != name0:
            gc.disable()
            log, name0 = pickle.load(open(os.path.join(src, read + ".pkl"), "rb")), read
            gc.enable()
        full = bind(log, page, {env: "1"})
        if staves is None:
            e = next(e for e in full if (e.get(N.STAFF_KEY) or {}).get("refused") == "only_one_end_at_the_other_staffs_notes")
            ords = [e["ordinal"]]
            staves = [x.split("/", 2)[2] for x in (e["home"], e[N.STAFF_KEY]["candidates"][0]["staff"])]
        rows = json.loads(json.dumps(cut(log, page, staves, ords), default=lambda o: list(o) if isinstance(o, (set, tuple, frozenset)) else o.item()))
        off_full = bind(log, page, {})
        for envs, whole in (({}, off_full), ({env: "1"}, full)):
            small = {e["ordinal"]: seen(e) for e in bind(load_cut(rows), page, envs)}
            for o in ords:
                a = json.dumps([seen(e) for e in whole if e["ordinal"] == o], default=str, sort_keys=True)
                b = json.dumps([small.get(o)], default=str, sort_keys=True)
                if a != b:
                    print("CUT DIFFERS", name, o, envs, "\n  whole", a[:700], "\n  cut  ", b[:700])
        out[name] = dict(page=page, runs=ords, env=env, where=where, truth=truth, rows=rows)
        print(name, len(rows), "rows", ords, staves, flush=True)
    with gzip.GzipFile(dst, "wb", mtime=0) as f:
        f.write(json.dumps(out, separators=(",", ":")).encode())
    print(os.path.getsize(dst) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:])
