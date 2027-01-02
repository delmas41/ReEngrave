"""usage: run.py TREE SLICE OUTSTEM [--sample]

ROADMAP 2.770 probe. Re-decides one slice of the 2027-01-01 landing read (its UNSET record) with the code of TREE, exactly as
`does_it_work.decide` does, times each phase, and writes OUTSTEM.musicxml, OUTSTEM.rows.jsonl (every row as the record FILE
holds it, one per line, plus summary, export report and a sample of the derived bases spelled out) and OUTSTEM.times.json.
`--sample` adds an in-process stack sampler (OUTSTEM.samp.json)."""
import collections, hashlib, json, os, resource, sys, threading, time

tree, slice_, stem = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, tree)
os.chdir(tree)
for k in [k for k in os.environ if k.startswith("OMR_")]:
    del os.environ[k]
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
REC = "/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/landing/%s.unset.rec.json" % slice_

C = collections.Counter()
stop = False
main = threading.main_thread().ident


def sampler():
    last = time.perf_counter()
    while not stop:
        time.sleep(0.02)
        now = time.perf_counter()
        dt, last = now - last, now
        fr = sys._current_frames().get(main)
        st = []
        while fr is not None:
            c = fr.f_code
            f = c.co_filename
            i = f.find("/tools/")
            f = f[i + 7:] if i >= 0 else "LIB/" + "/".join(f.split("/")[-2:])
            st.append("%s:%s:%d" % (f, c.co_name, fr.f_lineno))
            fr = fr.f_back
        st.reverse()
        C[tuple(st)] += dt


T = collections.OrderedDict()
t0 = last = time.perf_counter()
c0 = time.process_time()


def mark(name):
    global last
    now = time.perf_counter()
    T[name] = round(now - last, 1)
    last = now


GC = collections.Counter()
if "--gc" in sys.argv:
    import gc

    def _gc(phase, info, _t=[0.0]):
        if phase == "start":
            _t[0] = time.perf_counter()
        else:
            GC["s%d" % info["generation"]] += time.perf_counter() - _t[0]
            GC["n%d" % info["generation"]] += 1

    gc.callbacks.append(_gc)

if os.environ.get("PROBE_GC_THRESHOLD"):
    import gc
    gc.set_threshold(*[int(x) for x in os.environ["PROBE_GC_THRESHOLD"].split(",")])

if "--sample" in sys.argv:
    threading.Thread(target=sampler, daemon=True).start()

from tools.omr.staged import export as E, lane_report as L
from tools.omr.staged.case_book import release_spelled
from tools.omr.staged.record_io import load_record, json_default
from tools.omr.staged.review import rerun as RR

rec = load_record(REC)["record"]
rec["verdicts"] = []
mark("load")
log, _ = RR.rebuild_gather(rec)
del rec
mark("rebuild")
RR.run_stages(log)
mark("stages")
j, summ = log.to_json(lazy_basis=True), log.summary()
mark("to_json")
with L.traced_export():
    xml, report = E.to_musicxml({"record": j, "summary": summ})
release_spelled()
mark("export")
decide_s = round(time.perf_counter() - t0, 1)
cpu_s = round(time.process_time() - c0, 1)
stop = True

open(stem + ".musicxml", "w").write(xml)
n_basis = 0
h = hashlib.sha1()
with open(stem + ".rows.jsonl", "w") as fh:
    for kind in ("observations", "abstentions", "verdicts"):
        for i, r in enumerate(j[kind]):
            if r.get("basis_from") == "considered":
                if i % 97 == 0:
                    h.update(json.dumps([r["id"], list(r["basis"])]).encode())
                    n_basis += 1
                r = {k: v for k, v in r.items() if k != "basis"}
            fh.write(json.dumps(r, default=json_default, separators=(",", ":")) + "\n")
    fh.write(json.dumps({"summary": summ}, default=str) + "\n")
    fh.write(json.dumps({"export_report": report}, default=str) + "\n")
    fh.write(json.dumps({"spelled_basis_sample": [n_basis, h.hexdigest()], "counts": j["counts"]}) + "\n")
if GC:
    T["gc"] = {k: round(v, 1) for k, v in sorted(GC.items())}
T.update(decide=decide_s, cpu=cpu_s, load1=round(os.getloadavg()[0], 1),
         peak_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 30), 2))
json.dump(T, open(stem + ".times.json", "w"))
if C:
    json.dump([[list(k), v] for k, v in C.items()], open(stem + ".samp.json", "w"))
print(slice_, json.dumps(T))
