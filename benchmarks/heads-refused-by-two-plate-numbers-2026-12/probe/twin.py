import json,sys
rows=json.load(open(sys.argv[1])); key=json.load(open(sys.argv[2])) if len(sys.argv)>2 else None
def staffkey(s): return "/".join(s.split("/")[1:4])
kept=[r for r in rows if r["status"] in ("kept","narrowed")]
def twin(r):
    x0,y0,x1,y1=r["bbox_page"]; cx,cy=(x0+x1)/2,(y0+y1)/2; best=None
    for k in kept:
        if k["subject"].split("/")[1]!=r["subject"].split("/")[1]: continue
        a0,b0,a1,b1=k["bbox_page"]
        ix=max(0,min(x1,a1)-max(x0,a0)); iy=max(0,min(y1,b1)-max(y0,b0))
        if ix*iy>0:
            frac=ix*iy/((x1-x0)*(y1-y0))
            if best is None or frac>best[0]: best=(frac,k["subject"],k["status"],round(k["w_page_sp"],2))
    return best
if key:
    for k in key:
        r=next(x for x in rows if x["subject"]==k["subject"])
        print(k["n"],k["subject"],k["cls"],k["status"],"w%.2f h%.2f c%.2f"%(k["w_page_sp"],k["h_page_sp"],k["conf"]),twin(r))
else:
    import collections
    c=collections.Counter()
    for r in rows:
        if r["status"] in("too_narrow","is_a_dot"):
            t=twin(r); c[(r["status"], "twin>=0.5" if t and t[0]>=0.5 else ("twin<0.5" if t else "no_twin"))]+=1
    print(c)
