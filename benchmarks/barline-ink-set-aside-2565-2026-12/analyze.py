"""ROADMAP 2.565 -- the counts from probe.py's marks.json, per set and plate.  python3 analyze.py MARKS.json > summary.txt"""
import collections
import json
import sys


def fam(cls):
    c = str(cls).lower()
    for p, f in (("notehead", "head"), ("rest", "rest"), ("accidental", "acc"), ("keyflat", "acc"), ("keysharp", "acc"),
                 ("keynatural", "acc"), ("flag", "flag"), ("augmentationdot", "dot"), ("clef", "clef"), ("dynamic", "dyn")):
        if c.startswith(p):
            return f
    return "other"


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def same_box(arm, m, thr=0.3):
    """the detector box of the mark's own family over the mark's own box"""
    return any(fam(k) == fam(m["cls"]) and iou(b, m["region"]) >= thr for k, _s, b in arm.get("boxes", ()))


def fam_in(arm, f):
    return any(fam(k) == f for k, _s, _b in arm.get("boxes", ()))


def uncovered(arm):
    return [u for u in arm["unboxed"] if (u.get("coverage") or 0) < 0.5]


def main(path):
    D = json.load(open(path))
    M = [m for m in D["marks"] if "m" in m]
    err = [m for m in D["marks"] if "error" in m]
    print("pages:", json.dumps(D["pages"]))
    print("marks measured %d, errors %d %s" % (len(M), len(err), [e["error"][:80] for e in err[:3]]))
    print("null-edge pool %d" % D["null_pool"])
    det = any("boxes" in m["m"]["arms"]["raw"] for m in M)
    sets = collections.defaultdict(list)
    for m in M:
        sets[(m["set"], m["plate"])].append(m)
    print("\n== POINT 2: the ink (touch = the mark's erased-ink piece holds barline ink; near = within a quarter space; cut = the mark's"
          " ink crosses the bar's cut)")
    for (s, pl), ms in sorted(sets.items()):
        n = len(ms)
        t = sum(m["m"]["touch"] for m in ms)
        nr = sum(m["m"]["near"] for m in ms)
        c = sum(m["m"]["cut"] for m in ms)
        out = sum(m["m"]["outside_cell_share"] > 0.2 for m in ms)
        noink = sum(m["m"]["ink_px_c"] == 0 for m in ms)
        print("  %-22s %-8s n=%3d  touch %3d  near(<=1/4 sp) %3d  cut %3d  >20%% of ink outside its bar's crop %3d  no ink found %d"
              % (s, pl, n, t, nr, c, out, noink))
    print("\n== POINT 3a: the ink pieces every per-cell ink reader starts from (own piece = a piece holding the mark's ink stays within"
          " half a space of the mark)")
    for (s, pl), ms in sorted(sets.items()):
        r = collections.Counter()
        for m in ms:
            a = m["m"]["arms"]
            for arm in ("raw", "masked", "ext"):
                r[arm + "_own"] += a[arm]["own_piece"]
            r["split"] += a["masked"]["n_pieces"] > a["raw"]["n_pieces"]
            r["joined"] += a["masked"]["n_pieces"] < a["raw"]["n_pieces"]
            r["gain_own"] += a["masked"]["own_piece"] and not a["raw"]["own_piece"]
            r["lose_own"] += a["raw"]["own_piece"] and not a["masked"]["own_piece"]
            r["touch_gain_own"] += m["m"]["touch"] and a["masked"]["own_piece"] and not a["raw"]["own_piece"]
            r["stub_raw"] += bool(a["raw"].get("stubs"))
            r["stub_masked"] += bool(a["masked"].get("stubs"))
            r["stub_tall"] += any(q["h_sp"] >= 1.0 for q in a["masked"].get("stubs", ()))
        print("  %-22s %-8s n=%3d  own piece raw %3d masked %3d ext %3d | became own %d (of them touching %d), stopped being own %d,"
              " more pieces %d, fewer %d | leftover stubs in the place raw %d masked %d (a space or taller %d)" % (
            s, pl, len(ms), r["raw_own"], r["masked_own"], r["ext_own"], r["gain_own"], r["touch_gain_own"], r["lose_own"], r["split"],
            r["joined"], r["stub_raw"], r["stub_masked"], r["stub_tall"]))
    print("\n== POINT 3b: the unboxed-rest reader (clusters it FILES in the mark's place; uncovered = no detector box over it)")
    for (s, pl), ms in sorted(sets.items()):
        r = collections.Counter()
        for m in ms:
            a = m["m"]["arms"]
            for arm in ("raw", "masked", "ext"):
                r[arm] += bool(a[arm]["unboxed"])
                r[arm + "_unc"] += bool(uncovered(a[arm]))
            r["new_unc"] += bool(uncovered(a["masked"])) and not uncovered(a["raw"])
            r["lost_unc"] += bool(uncovered(a["raw"])) and not uncovered(a["masked"])
            r["new_unc_ext"] += bool(uncovered(a["ext"])) and not uncovered(a["raw"])
        print("  %-22s %-8s n=%3d  filed raw %3d masked %3d ext %3d | uncovered raw %3d masked %3d ext %3d | new uncovered masked %d ext %d,"
              " lost uncovered %d" % (s, pl, len(ms), r["raw"], r["masked"], r["ext"], r["raw_unc"], r["masked_unc"], r["ext_unc"],
                                      r["new_unc"], r["new_unc_ext"], r["lost_unc"]))
    if det:
        print("\n== POINT 3c: THE DETECTOR (production weights, conf 0.25) on the bar's crop: raw / barline painted white / white and cut"
              " 1 space past the barline")
        for (s, pl), ms in sorted(sets.items()):
            r = collections.Counter()
            for m in ms:
                a = m["m"]["arms"]
                if s in ("right_truth", "box_on_barline_2560B"):
                    for arm in ("raw", "masked", "ext"):
                        r[arm] += same_box(a[arm], m)
                    r["lost"] += same_box(a["raw"], m) and not same_box(a["masked"], m)
                    r["lost_ext"] += same_box(a["raw"], m) and not same_box(a["ext"], m)
                elif s in ("lost_rest_2561", "lost_sign_2559"):
                    f = m["want"]
                    for arm in ("raw", "masked", "ext"):
                        r[arm] += fam_in(a[arm], f)
                    r["found"] += fam_in(a["masked"], f) and not fam_in(a["raw"], f)
                    r["found_ext"] += fam_in(a["ext"], f) and not fam_in(a["raw"], f)
                    r["lost"] += fam_in(a["raw"], f) and not fam_in(a["masked"], f)
                # every arm: boxes in the place that the raw crop did not have (no same-family raw box over it, IoU 0.3)
                for arm in ("masked", "ext"):
                    new = [b for b in a[arm].get("boxes", ()) if not any(fam(k) == fam(b[0]) and iou(bb, b[2]) >= 0.3
                                                                         for k, _s, bb in a["raw"].get("boxes", ()))]
                    gone = [b for b in a["raw"].get("boxes", ()) if not any(fam(k) == fam(b[0]) and iou(bb, b[2]) >= 0.3
                                                                            for k, _s, bb in a[arm].get("boxes", ()))]
                    r[arm + "_new"] += len(new)
                    r[arm + "_gone"] += len(gone)
                    r[arm + "_new_kinds"] = r.get(arm + "_new_kinds", "") + "".join(" " + fam(b[0]) for b in new)
                r["raw_boxes"] += len(a["raw"].get("boxes", ()))
            if s in ("right_truth", "box_on_barline_2560B"):
                head = "own box kept: raw %3d masked %3d ext %3d | lost masked %d ext %d" % (r["raw"], r["masked"], r["ext"], r["lost"], r["lost_ext"])
            elif s in ("lost_rest_2561", "lost_sign_2559"):
                head = "a box of the right kind: raw %3d masked %3d ext %3d | found masked %d ext %d, lost %d" % (
                    r["raw"], r["masked"], r["ext"], r["found"], r["found_ext"], r["lost"])
            else:
                head = ""
            kinds = collections.Counter((r.get("masked_new_kinds") or "").split())
            print("  %-22s %-8s n=%3d  %s | boxes in the places raw %d; masked new %d gone %d; ext new %d gone %d; masked new kinds %s"
                  % (s, pl, len(ms), head, r["raw_boxes"], r["masked_new"], r["masked_gone"], r["ext_new"], r["ext_gone"], dict(kinds)))
    print("\n== per lost mark (2.561 rests, 2.559 signs)")
    for m in M:
        if m["set"] not in ("lost_rest_2561", "lost_sign_2559"):
            continue
        a = m["m"]["arms"]
        bx = lambda arm: ",".join(sorted({fam(k) for k, _s, _b in a[arm].get("boxes", ())}))
        print("  %-8s %-16s touch %-5s gap %-6s cut %-5s out %.2f | own %d/%d/%d | unboxed %d/%d/%d | det [%s] [%s] [%s] | %s" % (
            m["plate"], m["cell"], m["m"]["touch"], m["m"]["gap_sp"], m["m"]["cut"], m["m"]["outside_cell_share"],
            a["raw"]["own_piece"], a["masked"]["own_piece"], a["ext"]["own_piece"], len(a["raw"]["unboxed"]), len(a["masked"]["unboxed"]),
            len(a["ext"]["unboxed"]), bx("raw"), bx("masked"), bx("ext"), m["note"]))


if __name__ == "__main__":
    main(sys.argv[1])
