"""ROADMAP 2.378 stage 6i -- THE ORDER SWEEP on one saved page: the default order once (`saved` and `reread`), then every SINGLE move of a replayable page-wide claimant that
the driver's own rules allow (`page_pass.plan` refuses the others), each as one moved arm through the replay's own arm machinery (`claim_order_bench.run_order`, `compare`,
`render`; `claim_order_replay.verdict`). Test tooling: it decides nothing and changes no reader.

    python3 benchmarks/claim-order-2026-12/stage6i_sweep.py PLATE PAGE OUTDIR [--only N,N] [--limit SECONDS]

Why not `claim_order replay --move` fifteen times: each replay also re-runs the `saved` and `reread` arms (about 4 of its 6 minutes); here they run once and every moved arm
is compared with the `reread` arm (the default order read by the same process -- like with like), and `reread` is checked byte-identical to `saved`.
The shared replay lock (`/private/tmp/claude-501/reengrave-replay.lock`) is taken by mkdir (poll 30 s) for the whole page and only a lock THIS process made is removed.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
LOCK = pathlib.Path("/private/tmp/claude-501/reengrave-replay.lock")
REPLAYABLE_CLAIMANTS = ("barline", "meter_object", "clef", "column", "key_claim", "key_object", "clef_slot")   # the claimants of page_pass.REPLAYABLE, in written order


def allowed_moves():
    """[(claimant, 'before'|'after', other, new order)] -- one per DISTINCT order reached by taking one replayable claimant out and putting it in another place, that
    `page_pass.plan` accepts. Pure."""
    from tools.omr.staged import page_pass as PP
    base = PP.written_names()
    out = []
    for x in REPLAYABLE_CLAIMANTS:
        rest = [n for n in base if n != x]
        for i in range(len(rest) + 1):
            o = rest[:i] + [x] + rest[i:]
            if o == base:
                continue
            try:
                PP.plan(o)
            except PP.OrderRefused:
                continue
            out.append((x, "before", rest[i], o) if i < len(rest) else (x, "after", rest[-1], o))
    return out


def take_lock():
    while True:
        try:
            os.mkdir(LOCK)
            return
        except FileExistsError:
            time.sleep(30)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("plate")
    ap.add_argument("page", type=int)
    ap.add_argument("out")
    ap.add_argument("--only", default=None, help="comma list of move numbers (1-based)")
    ap.add_argument("--limit", type=float, default=None, help="stop starting new arms after this many seconds of work")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    take_lock()
    t_all = time.time()
    try:
        os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
        from tools.omr.staged import claim_order_bench as B
        from tools.omr.staged import claim_order_replay as RP
        from tools.omr.staged import page_pass as PP
        root = RP.pick_slices(a.plate, a.page)
        facts = RP.slice_facts(root, a.plate, a.page)
        os.environ[RP.ENV_SLICES] = str(root)
        os.environ[RP.ENV_GATE_COUNT] = "1"
        summ = out / "summary.txt"
        summ.write_text(RP.header_line(facts) + "\n")

        def log(s: str) -> None:
            with open(summ, "a") as fh:
                fh.write(s + "\n")

        moves = allowed_moves()
        log("%s p%d: %d single moves the driver's rules allow (of the 7 replayable claimants); baseline = the reread arm in the default order" % (a.plate, a.page, len(moves)))
        for i, (x, how, other, o) in enumerate(moves, 1):
            log("  move %2d: %s %s %s" % (i, x, how, other))
        want = {int(n) for n in a.only.split(",")} if a.only else None
        base_names = B.default_names()
        runs = {}
        runs["saved"] = B.run_order(a.plate, a.page, "saved", base_names, out)
        runs["reread"] = B.run_order(a.plate, a.page, "reread", base_names, out, extra_env={RP.ENV_REREAD: "1"})
        same = (pathlib.Path(runs["saved"]["stem"] + ".musicxml").read_bytes() == pathlib.Path(runs["reread"]["stem"] + ".musicxml").read_bytes())
        log("control: reread (default order) exported file %s the saved one" % ("IS byte-identical to" if same else "DIFFERS from"))
        gates = {}

        def gate_of(r):
            gj = pathlib.Path(r["stem"] + ".gate.json")
            return json.loads(gj.read_text()) if gj.exists() else None
        gates["saved"], gates["reread"] = gate_of(runs["saved"]), gate_of(runs["reread"])
        results = []
        for i, (x, how, other, o) in enumerate(moves, 1):
            if want is not None and i not in want:
                continue
            if a.limit is not None and time.time() - t_all > a.limit:
                log("move %2d: NOT RUN (time limit reached)" % i)
                continue
            label = "m%02d_%s_%s_%s" % (i, x, how, other)
            menv = {PP.ENV: "1"}
            try:
                r = B.run_order(a.plate, a.page, label, o, out, extra_env=dict(menv, **{RP.ENV_REREAD: "1", RP.ENV_FLAGS: json.dumps(sorted(menv))}))
            except Exception as e:                                   # a failed arm is reported, never read as "no change"
                log("move %2d (%s %s %s): FAILED -- %s" % (i, x, how, other, e))
                results.append(dict(n=i, claimant=x, how=how, other=other, failed=str(e)))
                continue
            g = gate_of(r)
            ver = RP.verdict(facts, {"saved": gates["saved"], "reread": gates["reread"], label: g})
            cmp_ = B.compare(a.plate, a.page, runs["reread"], r)
            w, j, c = cmp_["written"], cmp_["judged"], cmp_["claims"]
            res = dict(n=i, claimant=x, how=how, other=other, order=o, cannot_tell=ver["cannot_tell"], why=ver["why"], written_line=w["line"], n_changes=w["n_changes"],
                       changes=w["changes"], judged_scored=j["scored"], right_wrong=j["right_wrong"], right_lost=j["right_lost"], wrong_right=j["wrong_right"],
                       unwritten_wrong=j["unwritten_wrong"], unwritten_right=j["unwritten_right"], claims=c,
                       owner_changed=cmp_["ink_owner"]["n"], owner_of=cmp_["ink_owner"]["of"], owner_pairs=cmp_["ink_owner"]["pairs"], by_marks=cmp_["ink_owner"].get("by_marks"),
                       seconds=r["seconds_wall"], dir=r["dir"])
            if c.get("ran"):
                res["claim_right_wrong"] = len(c.get("right_wrong", ()))
            else:
                res["claim_right_wrong"] = None
            results.append(res)
            (out / (label + ".json")).write_text(json.dumps(res, indent=1, default=str))
            (out / (label + ".txt")).write_text("\n".join(B.render(a.plate, a.page, [runs["reread"], r], [cmp_], 200)) + "\n")
            line = "move %2d: %-12s %-6s %-14s | %s | judged right->wrong %d (of %d on page) lost %d | claim tiles right->wrong %s | strokes changing owner %d of %d | %s | %.0f s" % (
                i, x, how, other, "NOTHING CHANGED" if not w["n_changes"] else w["line"], len(j["right_wrong"]), j["scored"], len(j["right_lost"]),
                res["claim_right_wrong"] if res["claim_right_wrong"] is not None else "NOT RUN (%s)" % (c.get("why") or "?"),
                cmp_["ink_owner"]["n"], cmp_["ink_owner"]["of"], "CANNOT TELL" if ver["cannot_tell"] else "can tell", r["seconds_wall"])
            log(line)
            for pth in (r["stem"] + ".record.json", r["stem"] + ".settle.json"):
                pathlib.Path(pth).unlink(missing_ok=True)
            if not w["n_changes"]:                                    # nothing written differently: the arm's big files are not kept
                for ext in (".musicxml", ".boxes.json"):
                    pathlib.Path(r["stem"] + ext).unlink(missing_ok=True)
        for k in ("saved", "reread"):
            for ext in (".record.json", ".settle.json"):
                pathlib.Path(runs[k]["stem"] + ext).unlink(missing_ok=True)
        (out / "results.json").write_text(json.dumps(dict(plate=a.plate, page=a.page, slices=facts, gates=gates, reread_same_as_saved=same, results=results), indent=1, default=str))
        log("done in %.0f s" % (time.time() - t_all))
    finally:
        try:
            os.rmdir(LOCK)                                            # ours: this process's mkdir made it (take_lock returned)
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
