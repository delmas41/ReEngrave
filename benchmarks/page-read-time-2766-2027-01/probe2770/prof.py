"""usage: prof.py OUTSTEM.samp.json [FOCUS substring] : self and inclusive shares of the sampled decide, and (with FOCUS) who calls it."""
import collections, json, sys

stacks = json.load(open(sys.argv[1]))
total = sum(v for _s, v in stacks)
self_ = collections.Counter()
incl = collections.Counter()
line = collections.Counter()
for st, v in stacks:
    fns = [x.rsplit(":", 1)[0] for x in st]
    self_[fns[-1]] += v
    line[st[-1]] += v
    for f in set(fns):
        incl[f] += v
print("total %.1f s" % total)
if len(sys.argv) > 2:
    focus = sys.argv[2]
    callers, inside, lines = collections.Counter(), collections.Counter(), collections.Counter()
    for st, v in stacks:
        idx = [i for i, x in enumerate(st) if focus in x]
        if not idx:
            continue
        i = idx[0]
        callers[" < ".join(x for x in reversed(st[max(0, i - 4):i]))] += v
        inside[st[-1]] += v
    print("-- called from")
    for k, v in callers.most_common(15):
        print("%5.1f%% %s" % (100 * v / total, k))
    print("-- time spent at (leaf lines under it)")
    for k, v in inside.most_common(25):
        print("%5.1f%% %s" % (100 * v / total, k))
    sys.exit()
print("-- self")
for k, v in self_.most_common(30):
    print("%5.1f%% %s" % (100 * v / total, k))
print("-- self by line")
for k, v in line.most_common(30):
    print("%5.1f%% %s" % (100 * v / total, k))
print("-- inclusive")
for k, v in incl.most_common(70):
    print("%5.1f%% %s" % (100 * v / total, k))
