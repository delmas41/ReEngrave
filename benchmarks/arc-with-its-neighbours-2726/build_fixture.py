"""ROADMAP 2.726: cut the REAL staves of a judged case out of a decided log, for `tools/omr/tests/test_arc_with_its_neighbours_2_726.py`.

    build_fixture.py LOGDIR OUT.json.gz [2.728 | 2.734 | 2.744 | 2.759]

LOGDIR holds `NAME.pkl.gz`: the log of a saved read as it stood when `adjudicate_page_arc_binding` was asked (GATHER rows plus every verdict decided before it).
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
from tools.omr.staged import arc_whole_curve as C
from tools.omr.staged import arc_named_after as NA
from tools.omr.staged import record as R
from tools.omr.staged.record import Q
from tools.omr.tests.arc_cut import bind, load_cut

W, P, S = N.ENV_WHOSE_NOTES, N.ENV_PAIR, N.ENV_CHANGED_SIGN
#: name: (read, page, staves, run ordinals watched, switch, where, what his truth or the print says)
CASES = {
    "whose_violin_not_timpani_p14": ("bra14", 14, ["1/6", "1/7"], [24, 67], W, "Brahms p14 bars 273, 277", "his Violin I slurs; our file also had them on the Timpani staff above"),
    "whose_one_end_only_p4": ("bra4", 4, None, None, W, "Brahms p4", "a tip at another staff's note, the other end at none"),
    "pair_flutes_p1": ("bra11925", 1, ["0/0"], [139, 142, 160, 163, 171, 172], P, "Brahms p1 Flute bar 11", "his four slurs; the tie inside stays a tie"),
    "pair_bassoons_p2": ("lit12", 2, ["1/2"], [37, 39, 73, 75], P, "Litolff p2 Bassoons bar 71", "his two slurs"),
    "sign_flute_p25": ("bra11925", 25, ["0/0", "1/0"], [18, 118], S, "Brahms p25 Flute bars 481-482, a system break", "his slur, D-flat to D"),
    "sign_horn_p25": ("bra11925", 25, ["1/5"], [89], S, "Brahms p25 Horn bars 490-491", "his slur"),
    "sign_repeats_p1": ("bra11925", 1, ["0/1", "1/1"], [209], S, "Brahms p1 Oboe, a system break", "his tie: the flat is only printed again"),
}
#: ROADMAP 2.728
CASES_2728 = {
    "pieces_oboe_p1": ("bra11925", 1, ["0/1"], [37, 61], C.ENV_PIECES, "Brahms p1 Oboe bar 8", "his one slur over the bar; a hairpin breaks it"),
    "pieces_violin_p9": ("lit789", 9, ["0/8"], [0, 10, 85], C.ENV_PIECES, "Litolff p9 Violin bars 279-281", "his tie, traced in three pieces"),
    "pieces_corner_p2": ("lit12", 2, ["1/4"], [108, 121], C.ENV_PIECES, "Litolff p2 Violin I bars 78-82", "two slurs"),
    "tip_violin_p3": ("lit3", 3, ["1/7"], [31, 48, 97], C.ENV_TIP, "Litolff p3 Violin I bars 91, 101-102, 108", "his slurs"),
    "tip_dot_p1": ("lit12", 1, ["1/7"], [45], C.ENV_TIP, "Litolff p1, second system, staff 7", "the tip has left the second note and not reached the dotted third"),
    "tip_never_p1": ("bra11925", 1, ["1/9"], [59, 87, 125], C.ENV_TIP, "Brahms p1 Violin II bars 16-18", "his tie at 87; 125 is right today"),
    "tip_unread_pitch_p1": ("lit12", 1, ["1/0"], [9], C.ENV_TIP, "Litolff p1 Flutes bars 46-47", "his ties on both notes; the first chord's places are unread"),
    "tip_other_staff_p14": ("bra14", 14, ["1/6", "1/7"], [67], C.ENV_TIP, "Brahms p14, second system, staff 6", "another staff's slur"),
    "tip_tie_inside_p1": ("bra11925", 1, ["1/10"], [112], C.ENV_TIP, "Brahms p1 Viola bars 17-18", "his tie F3-F3 and the slur outside it, touching: traced as one"),
    "tip_tie_has_its_own_p1": ("bra11925", 1, ["0/0"], [133, 139], C.ENV_TIP, "Brahms p1 Flute bar 11", "his tie (133) and his slur outside it (139)"),
    "one_end_second_tie_p1": ("bra11925", 1, ["0/0"], [171, 172], C.ENV_ONE_END, "Brahms p1 Flute bar 12", "his two ties, one for each player"),
    "one_end_violin2_p1": ("bra11925", 1, ["1/9"], [57, 59, 87, 91, 125], C.ENV_ONE_END, "Brahms p1 Violin II bars 16-18", "87 his tie; 125 a slur of its own: 'It is'"),
    "one_end_viola_p1": ("bra11925", 1, ["1/10"], [2], C.ENV_ONE_END, "Brahms p1 Viola bar 18", "a slur of its own: 'Yes it is'"),
    "one_end_opposite_p1": ("bra11925", 1, ["0/3"], [159], C.ENV_ONE_END, "Brahms p1 Bassoon bar 11", "one slur for each player"),
    "outer_horn_p3": ("lit3", 3, ["0/4"], [76], C.ENV_OUTER, "Litolff p3 Horn bars 89-90", "his ties, no slur"),
}

#: ROADMAP 2.734
CASES_2734 = {
    "clarinet_490_p25": ("bra11925", 25, ["1/2"], [5, 104], NA.ENV, "Brahms p25 Clarinet bars 490-491", "F sharp to F natural: a slur; the D under it a tie"),
    "clarinet_94_p3": ("lit3", 3, ["0/2"], [101, 104], NA.ENV, "Litolff p3 Clarinet bars 94-95", "his ties C5 and B flat 4; no sign printed"),
}

#: ROADMAP 2.744 (LOGDIR's `lit45.pkl.gz`: the saved 12-30 gather of Litolff p4-5 decided with 2.734 on)
CASES_2744 = {
    "flute_168_p5": ("lit45", 5, ["1/0"], [57], NA.ENV, "Litolff p5 Flute bars 168-169, top note", "his E flat 6 in bar 169; bar 168's head is misread"),
}


#: ROADMAP 2.759 (LOGDIR's `lit69.pkl.gz`: the log of the 12-31 unset read of the full-size Litolff p7-9 after all stages). Checked with every slur rule at its
#: default (rules of 2.726 and 2.728 C, D on), the switch unset and on -- not with every other rule off, as the cases above are.
CASES_2759 = {
    "flute_288_p9": ("lit69", 9, ["1/0"], [36], "OMR_ARC_NEVER_WRITTEN_ON_INK_HELD_UNREAD", "Litolff p9 Flute bar 288 (full size)", "his C6+Eb6 tied; the C is a head held back from the arcs"),
}
DEFAULT_ON = (N.ENV_WHOSE_NOTES, N.ENV_PAIR, N.ENV_CHANGED_SIGN, C.ENV_ONE_END, C.ENV_OUTER)


def near(b, area, m):
    return b[0] < area[2] + m and b[2] > area[0] - m and b[1] < area[3] + m and b[3] > area[1] - m


def cut(log, page, staves, ordinals, also=()):
    want = set(A.REGISTRY[Q.PAGE_ARC_BINDING].wants) | {w for q in also for w in A.REGISTRY[q].wants}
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
    return {k: v for k, v in e.items() if k in ("status", "kind", "why", "home", "start", "stop", "rule", N.STAFF_KEY, N.PAIR_KEY, N.SIGN_KEY, C.PIECES_KEY, C.TIP_KEY, C.ONE_END_KEY, C.OUTER_KEY, "held_ink", "kind_unread", "kind_evidence",
                                               "places_by_ink", "one_place_by_ink")}


def main(src, dst, lane="2.726"):
    out, name0, log = {}, None, None
    base = {e: "1" for e in DEFAULT_ON} if lane == "2.759" else {}
    for name, (read, page, staves, ords, env, where, truth) in sorted({"2.728": CASES_2728, "2.734": CASES_2734, "2.744": CASES_2744, "2.759": CASES_2759}.get(lane, CASES).items(), key=lambda t: t[1][0]):
        if read != name0:
            gc.disable()
            log, name0 = pickle.load(gzip.open(os.path.join(src, read + ".pkl.gz"))), read
            gc.enable()
        full = bind(log, page, dict(base, **{env: "1"}))
        if staves is None:
            e = next(e for e in full if (e.get(N.STAFF_KEY) or {}).get("refused") == "only_one_end_at_the_other_staffs_notes")
            ords = [e["ordinal"]]
            staves = [x.split("/", 2)[2] for x in (e["home"], e[N.STAFF_KEY]["candidates"][0]["staff"])]
        rows = json.loads(json.dumps(cut(log, page, staves, ords, also=(Q.HEAD_STEM,) if lane == "2.759" else ()), default=lambda o: list(o) if isinstance(o, (set, tuple, frozenset)) else o.item()))
        off_full = bind(log, page, base)
        for envs, whole in ((base, off_full), (dict(base, **{env: "1"}), full)):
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
