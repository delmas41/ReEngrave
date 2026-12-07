"""2.386 r2: OFF vs each ON arm (grp = OMR_STEM_GROUP_BY_INK, ovh = OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG, both) on the pages run_r2.sh read -> SUMMARY (small).
    python3 out/print/stem-2386/summary_r2.py RAWDIR OUT_SUMMARY.txt PLATE:PAGE [...]
Per page: notes gained / lost / changed by kind (one line per changed glyph), and the judged tiles that went right -> wrong (must be 0)."""
import collections
import json
import pathlib
import subprocess
import sys

raw, outp, pages = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3:]
root = pathlib.Path(__file__).resolve().parents[3]
lines = ["2.386 r2 OMR_STEM_GROUP_BY_INK off -> on (one saved page each; this tree); judged: tools.omr.staged.judged score --doc PLATE", ""]


def kind(n):
    return "%s%s%s" % (n[0], "." * n[1], "(blue)" if n[2] else "")


def judged(plate, rec, js):
    r = subprocess.run([sys.executable, "-m", "tools.omr.staged.judged", "score", str(rec), "--doc", plate, "--json", str(js)],
                       cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return {(t["item"], t["tile"], str(t["subject"])): t["status"] for t in json.loads(js.read_text())["tiles"]}


total_rw = 0
for pp, arm in [(pp, arm) for pp in pages for arm in ("grp", "ovh", "both")]:
    plate, page = pp.split(":")
    a = raw / ("%s-p%s-off" % (plate, page))
    b = raw / ("%s-p%s-%s" % (plate, page, arm))
    try:
        A = json.loads(pathlib.Path(str(a) + ".notes.json").read_text())
        B = json.loads(pathlib.Path(str(b) + ".notes.json").read_text())
    except OSError:
        lines.append("%s p%s [%s]: MISSING (an arm did not finish)" % (plate, page, arm))
        continue
    gained, lost, changed = collections.Counter(), collections.Counter(), collections.Counter()
    rows = []
    for g in sorted(set(A) | set(B)):
        wa = [kind(n) for n in A.get(g, [])]
        wb = [kind(n) for n in B.get(g, [])]
        if wa == wb:
            continue
        if not wa:
            gained[wb[0]] += 1
        elif not wb:
            lost[wa[0]] += 1
        else:
            changed["%s->%s" % (wa[0], wb[0])] += 1
        rows.append("    %s  %s -> %s" % (g, wa or "-", wb or "-"))
    ja = judged(plate, str(a) + ".record.json", raw / ("%s-p%s-off.judged.json" % (plate, page)))
    jb = judged(plate, str(b) + ".record.json", raw / ("%s-p%s-%s.judged.json" % (plate, page, arm)))
    rw = []
    if ja is not None and jb is not None:
        rw = [k for k in ja if ja[k] == "right" and jb.get(k) == "wrong"]
        fixed = [k for k in ja if ja[k] == "wrong" and jb.get(k) == "right"]
    total_rw += len(rw)
    lines.append("%s p%s [%s]: gained %s  lost %s  changed %s   judged right->wrong %s  wrong->right %s" % (
        plate, page, arm, dict(gained), dict(lost), dict(changed), len(rw) if ja is not None else "n/a (score failed)",
        len(fixed) if ja is not None and jb is not None else "n/a"))
    lines += rows
    lines += ["    judged right->wrong: %s" % k for k in rw]
lines += ["", "TOTAL judged right->wrong: %d (must be 0)" % total_rw, "done"]
outp.write_text("\n".join(lines) + "\n")
