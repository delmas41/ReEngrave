"""All hosts + loose in one (part, measure) in BASE and TAG. usage: bar.py PLATE PART MEASURE"""
import json,sys
pl,part,meas=sys.argv[1:4]
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare/rank/"
for arm in("base","tag"):
    X=json.load(open(R+pl+"."+arm+"-all.symbols.json"))
    print("==",arm)
    for h in X["hosts"]:
        if h["part"]==part and h["measure"]==meas:
            print(" H",h["kind"],h["rg"],h["type"],h["pitch"],"blue" if h["blue"] else "","ons",h["onset"],"v",h["voice"],"chord" if h["chord"] else "",h.get("sub"))
    for d in X["loose"]:
        if d["part"]==part and d["measure"]==meas: print(" L",d["kind"],d["value"])
