"""usage: calls.py TREE SLICE : cProfile of one re-decide (ROADMAP 2.770); prints call counts and own seconds of the heaviest."""
import cProfile, pstats, runpy, sys, tempfile, os

tree, slice_ = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
out = tempfile.mkdtemp(dir=sys.argv[3])
sys.argv = [os.path.join(here, "run.py"), tree, slice_, os.path.join(out, slice_)]
pr = cProfile.Profile()
pr.enable()
runpy.run_path(sys.argv[0], run_name="__main__")
pr.disable()
st = pstats.Stats(pr)
rows = sorted(st.stats.items(), key=lambda kv: -kv[1][2])[:28]
for (f, line, name), (cc, nc, tt, ct, _c) in rows:
    print("%11d calls %6.1f s own %6.1f s all  %s:%d %s" % (nc, tt, ct, f.split("/tools/")[-1][-60:], line, name))
for name_ in ("_one_signal", "_admit", "to_key", "correlated_groups", "check", "closure", "row", "all_rows", "find", "union"):
    for (f, line, name), (cc, nc, tt, ct, _c) in st.stats.items():
        if name == name_ and "/omr/staged/" in f:
            print("FN %-20s %11d calls %6.1f s all  %s" % (name, nc, ct, f.split("/tools/")[-1]))
