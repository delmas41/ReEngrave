import pickle, sys, collections
import finder as F, finder3 as F3, known as K, union as U
hosts = pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/w/lit_hosts.pkl', 'rb'))
kn = K.known()
def locate(page, ins, bar):
    part = K.PART[ins]
    out = []
    for h in hosts:
        if h['kind'] == 'note' and h['part'] == part and h['measure'] == str(bar) and h['page'] == page:
            sy, st = [int(x) for x in h['rg'].split('/')[2:4]]
            out.append((sy, st, h['box'], h['pitch'], h['type']))
    return out
def run(verbose=True):
    sites = {p: U.merged('lit', p) for p in (2, 3)}
    res = {}
    for (page, ins, bar), src in sorted(kn.items()):
        loc = locate(page, ins, bar)
        if not loc:
            res[(page, ins, bar)] = ('nohost', None); continue
        found = None
        for s in sites[page]:
            for sy, st, b, pit, ty in loc:
                if s['system'] == sy and s['staff'] == st and b[0] - 2.5 * s['sp'] <= s['cx'] <= b[2] + 2.5 * s['sp'] and b[1] - 3 * s['sp'] <= s['cy'] <= b[3] + 3 * s['sp']:
                    found = s
        res[(page, ins, bar)] = ('found' if found else 'miss', found, loc)
    return res, sites
if __name__ == '__main__':
    res, sites = run()
    c = collections.Counter(v[0] for v in res.values())
    print(c)
    for k, v in res.items():
        if v[0] != 'found':
            print(k, v[0], [(l[3], l[4], [round(x) for x in l[2]]) for l in (v[2] if len(v) > 2 else [])][:4])
