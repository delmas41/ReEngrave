"""ROADMAP 2.553 step 0 (no code): per nudge and per kind, how often a differing written item is wrong on Sean's three pages, from 2.535's items.json.  python3 step0.py ITEMS_JSON"""
import sys
import json, collections
d = json.load(open(sys.argv[1]))
rows = d['rows']
def base_sig(r): return ('wrong' if r['wrong'] else 'right', r['got'])
def cfrag(r, a):
    if a not in r['diff_arms']: return False
    s = r['arm_got'].get(a)
    if s is None: return True  # unwritten in arm
    return (s[0], s[1]) != base_sig(r)
arms = ['xp1','xm1','xp2']
print("check xp1 agrees with fragile_c_xp1:", sum(cfrag(r,'xp1') != r['fragile_c_xp1'] for r in rows))
def tab(pred, label):
    t = collections.defaultdict(lambda: [0,0,0,0,0,0])  # sr sw fr fw hidden_total hidden_caught
    for r in rows:
        k = r['kind']
        f = pred(r)
        t[k][(2 if f else 0) + (1 if r['wrong'] else 0)] += 1
        t['ALL'][(2 if f else 0) + (1 if r['wrong'] else 0)] += 1
        if r['hidden']:
            t[k][4]+=1; t['ALL'][4]+=1
            if f: t[k][5]+=1; t['ALL'][5]+=1
    print("\n##", label)
    print("| kind | stable right | stable wrong | differ right | differ wrong | P(wrong|differ) | P(wrong|same) | ratio | hidden wrong caught |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k in sorted(t, key=lambda k:(k=='ALL',k)):
        sr,sw,fr,fw,h,hc = t[k]
        pf = fw/(fr+fw) if fr+fw else None; ps = sw/(sr+sw) if sr+sw else None
        ratio = (pf/ps) if pf is not None and ps else None
        f = lambda x: '-' if x is None else ('%.3f'%x)
        print(f"| {k} | {sr} | {sw} | {fr} | {fw} | {f(pf)} | {f(ps)} | {f(ratio) if ratio else ('inf' if pf else '-')} | {hc}/{h} |")
    return t
for a in arms: tab(lambda r,a=a: cfrag(r,a), "arm "+a+" alone (content change)")
tab(lambda r: r['fragile_c'], "any arm (content)")
