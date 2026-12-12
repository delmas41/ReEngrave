
import osimport json, glob, collections
S = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261210-night"
for pl, p in (('litolff', 4), ('litolff', 10), ('brahms', 4), ('brahms', 5)):
    d = json.load(open(os.environ.get("STUDY_2430_DIR", "out/2430/dump/") + f"study_{pl}_{p}.json"))
    G = {g: k for k, gs in d["lost_glyphs"].items() for g in gs if k in ("head", "rest", "flat", "accidental (other)", "clef", "flag")}
    V = collections.defaultdict(dict)
    for f in glob.glob(f"{S}/{pl}-keyed/*/verdicts.jsonl"):
        for line in open(f):
            for g in G:
                if f'"{g}"' in line:
                    r = json.loads(line)
                    if r["subject"] == g: V[g][r["quantity"]] = (r["outcome"], r.get("reason"))
    C = collections.Counter()
    for g, k in G.items():
        v = V.get(g, {})
        dur = v.get("duration"); nn = v.get("notehead_is_not_a_notehead"); rr = v.get("rest_is_not_a_rest")
        if k == "head":
            if nn and nn[1] != "notehead": C[(k, "refused as a head: " + str(nn[1]))] += 1
            elif dur and dur[0] != "decided": C[(k, "duration " + dur[0] + " " + str(dur[1]))] += 1
            else: C[(k, "decided")] += 1
        elif k == "rest":
            C[(k, str(rr) + " " + str(dur))] += 1
        else:
            C[(k, "no verdict in slice")] += 1
    print(pl, p, dict(C))
