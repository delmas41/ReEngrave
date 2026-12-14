"""ROADMAP 2.476: run p1 (marks joined to the barline's claim) and p3 (two marks in one piece) on every census page; one pickle out.
    PYTHONPATH=. python3 benchmarks/ink-joined-to-a-barline-2026-12/run_all.py > summary.txt"""
import sys, collections, pickle, time
sys.path.insert(0, "benchmarks/ink-joined-to-a-barline-2026-12"); sys.path.insert(0, ".")
import units as U, inklib as I
PAGES = {"litolff": [1, 2, 3, 4, 6, 8, 9, 10, 11, 16], "brahms": [0, 1, 4, 5, 8, 12, 14, 19, 25]}
if __name__ == "__main__":
    P1, P3, SAME = [], [], []
    for plate, pgs in PAGES.items():
        for pg in pgs:
            t = time.time(); P, rows = U.build(plate, pg)
            a = U.p1(P); b, same = U.p3(P); P1 += a; P3 += b; SAME.extend(same)
            print(plate, pg, "p1", dict(collections.Counter(x["kind"] for x in a)), "p3", len(b), "same_ink", len(same), round(time.time() - t), flush=True)
    pickle.dump((P1, P3, SAME), open(I.SCR / "p1p3.pkl", "wb"))
