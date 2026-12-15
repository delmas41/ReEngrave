import json,sys,collections
d=json.load(open(sys.argv[1]))
W={"moz":["staff/0/1/7","staff/4/1/7","staff/16/1/7","staff/20/0/7"],"tch":["staff/136/0/9","staff/136/0/14"]+[f"staff/{p}/{s}/2" for p,ss in((137,(0,1,2)),(138,(0,1,2)),(139,(0,1,2)),(140,(0,1))) for s in ss]+["staff/145/0/9","staff/145/0/14","staff/140/2/4","staff/142/0/0"],"brh":["staff/22/1/9"]}
print("== the 22")
for k,l in W.items():
    for sub in l:
        v=d.get(f"{k}:{sub}")
        p=[c for c in v["pin"]][:1]
        print(k,sub,"rec",v["meta"]["record"],"| OFF",v["off"].get("family"),v["off"].get("kind"),v["off"].get("why"),"| ON",v["on"].get("family"),v["on"].get("kind"),v["on"].get("why"),[(c["x0"],c["bar_width_spaces"],c["thin_beside_spaces"],c["why"],c.get("bowl_fill_upper"),c.get("bowl_fill_lower")) for c in p])
print("== every other changed")
ws={f"{k}:{s}" for k,l in W.items() for s in l}
for k,v in d.items():
    if k in ws or "off" not in v: continue
    o,n=v["off"],v["on"]
    if (o.get("kind"),o.get("why"),o.get("family"))!=(n.get("kind"),n.get("why"),n.get("family")):
        p=v["pin"][0]
        print(k,v["meta"]["record"],"|OFF",o.get("family"),o.get("kind"),o.get("why"),"|ON",n.get("family"),n.get("kind"),n.get("why"),"w",p.get("bar_width_spaces"),"thin",p.get("thin_beside_spaces"))
